import test, { type TestContext } from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { openStore } from '../src/store.ts'
import type { SetInput } from '../src/progression.ts'

const base = {name:'Barra fixa', modality:'calistenia', equipment:'Barra', metric:'reps'} as const
function fixture(t: TestContext) {
  const s = openStore()
  t.after(()=>s.close())
  const {id} = s.create(base)
  function log(ex: number, sets: SetInput[], body = 78000, setup = '') {
    const w = s.start(body)
    for (const set of sets) s.add(w,ex,set,setup)
    s.finish(w)
    return w
  }
  return {s,id,log}
}
const good = {reps:8,form:'boa'} as const

test('derivar em dois níveis copia os campos e preserva a origem exata', t=>{
  const {s,id} = fixture(t)
  const child = s.derive(id,{name:'Pronada',instructions:'Amplitude completa'})
  const leaf = s.derive(child.id,{name:'Pronada com peso',metric:'carga'})
  s.edit(id,{equipment:'Barra alta'})
  s.edit(child.id,{instructions:'Pausa'})
  assert.equal(s.item(child.id).equipment,'Barra')
  assert.equal(s.item(leaf.id).instructions,'Amplitude completa')
  assert.equal(leaf.parent_revision_id,child.revision_id)
  assert.equal(leaf.parent_id,child.id)
  assert.equal(leaf.modality,'calistenia')
  assert.throws(()=>s.db.prepare('UPDATE exercise SET parent_revision_id=? WHERE id=?').run(leaf.revision_id,id))
})
test('duplicatas, nomes vazios e pais ausentes não deixam cadastros órfãos',t=>{
  const {s,id} = fixture(t)
  assert.throws(()=>s.derive(id,{name:' BARRA   fixa '}))
  assert.throws(()=>s.derive(id,{name:'  '}))
  assert.throws(()=>s.derive(999,{name:'Ausente'}))
  assert.equal(s.db.prepare('SELECT count(*) AS n FROM exercise').get()!.n,1)
})
test('editar a base preserva o histórico e separa as metas por revisão',t=>{
  const {s,id,log} = fixture(t)
  s.manual(id,12)
  log(id,[good])
  const child = s.derive(id,{name:'Supinada'})
  assert.equal(s.goal(child.id),undefined)
  assert.equal(s.history(child.id).length,0)
  s.edit(id,{name:'Barra livre'})
  assert.equal(s.history(id)[0].name,'Barra fixa')
  assert.equal(s.goal(id),undefined)
  assert.equal(s.suggest(id).total,null)
})
test('aceita musculação, peso extra, elástico, contrapeso e isometria na mesma sessão',t=>{
  const {s,id} = fixture(t)
  const press = s.create({name:'Supino',equipment:'Barra',metric:'carga',modality:'musculacao'})
  const belt = s.derive(id,{name:'Com cinto',metric:'carga'})
  const assist = s.derive(id,{name:'Com ajuda',metric:'assistida'})
  const timed = s.derive(id,{name:'Suspensão',metric:'tempo'})
  const w = s.start(78000)
  s.add(w,press.id,{reps:10,added_g:60500})
  s.add(w,belt.id,{reps:3,added_g:5000})
  s.add(w,assist.id,{reps:4,band:'E1'})
  s.add(w,assist.id,{reps:4,assistance_g:10000})
  s.add(w,timed.id,{seconds:30})
  s.finish(w)
  assert.equal(s.history(press.id)[0].added_g,60500)
  assert.equal(s.history(belt.id)[0].body_g,78000)
  assert.equal(s.history(assist.id)[1].position,2)
  assert.equal(s.history(timed.id)[0].seconds,30)
  assert.equal(s.db.prepare('PRAGMA foreign_key_check').all().length,0)
  assert.equal(s.db.prepare('PRAGMA integrity_check').get()!.integrity_check,'ok')
})
test('valida modalidade de registro, medidas e transações de série',t=>{
  const {s,id} = fixture(t)
  const band = s.derive(id,{name:'Assistida',metric:'assistida'})
  const w = s.start()
  for (const invalid of [{},{reps:0},{reps:1.5},{seconds:15},{reps:1,seconds:5},{reps:5,added_g:5}])
    assert.throws(()=>s.add(w,id,invalid))
  for (const invalid of [{reps:2},{reps:2,band:' '},{reps:2,band:'E1',assistance_g:12}])
    assert.throws(()=>s.add(w,band.id,invalid))
  assert.equal(s.db.prepare('SELECT count(*) AS n FROM entry').get()!.n,0)
  assert.throws(()=>s.finish(w))
})
test('sessão encerrada rejeita acréscimos e alteração de resultados',t=>{
  const {s,id,log} = fixture(t)
  const w = log(id,[good])
  assert.throws(()=>s.add(w,id,good))
  assert.throws(()=>s.db.exec('UPDATE workout_set SET reps=999'))
  assert.throws(()=>s.db.exec('DELETE FROM workout_set'))
  assert.throws(()=>s.db.exec('UPDATE revision SET name=\'Outra\''))
  assert.throws(()=>s.finish(w))
})
test('meta manual só muda quando o usuário aceita a sugestão válida',t=>{
  const {s,id,log} = fixture(t)
  s.manual(id,20)
  log(id,[good,good])
  assert.equal(s.suggest(id).total,null)
  log(id,[good,good])
  const p = s.suggest(id)
  assert.equal(p.total,17)
  assert.equal(s.goal(id)!.total,20)
  assert.equal(s.accept(id,p).origin,'aceita')
  assert.equal(s.goal(id)!.total,17)
  log(id,[good,{...good,reps:9}])
  assert.throws(()=>s.accept(id,p))
  assert.equal(s.goal(id)!.total,17)
  assert.throws(()=>s.manual(id,0))
})
test('isometria propõe segundos e ignora a sessão ainda em andamento',t=>{
  const {s,id,log} = fixture(t)
  const x = s.derive(id,{name:'Suspensão',metric:'tempo'}).id
  log(x,[{seconds:20,form:'boa'}])
  log(x,[{seconds:25,form:'boa'}])
  s.add(s.start(),x,{seconds:12})
  assert.equal(s.suggest(x).total,26)
})
test('uma nova meta manual invalida a sugestão pendente e impede sobrescrita',t=>{
  const {s,id,log} = fixture(t)
  log(id,[good])
  log(id,[good])
  const pending = s.suggest(id)
  s.manual(id,10)
  assert.throws(()=>s.accept(id,pending))
  assert.equal(s.goal(id)!.total,10)
})
test('elástico e carga diferentes impedem sugestão',t=>{
  const {s,id,log} = fixture(t)
  const x = s.derive(id,{name:'Assistida',metric:'assistida'}).id
  const y = s.derive(id,{name:'Com peso',metric:'carga'}).id
  for (const band of ['E1','E2']) log(x,[{...good,band}])
  for (const added_g of [5000,6000]) log(y,[{...good,added_g}])
  assert.equal(s.suggest(x).total,null)
  assert.equal(s.suggest(y).total,null)
})
test('queda, técnica, peso corporal, séries ou configuração diferentes bloqueiam aumento',t=>{
  const {s,id,log} = fixture(t)
  log(id,[good])
  log(id,[{...good,reps:7}])
  assert.equal(s.suggest(id).total,null)
  log(id,[{reps:8}])
  assert.equal(s.suggest(id).total,null)
  log(id,[good])
  log(id,[good],79000)
  assert.equal(s.suggest(id).total,null)
  log(id,[good],79000,'Pausa')
  assert.equal(s.suggest(id).total,null)
  log(id,[good,good],79000,'Pausa')
  assert.equal(s.suggest(id).total,null)
})
test('reabrir o arquivo preserva a série e permite retomar o treino',t=>{
  const dir = mkdtempSync(join(tmpdir(),'treino-test-'))
  t.after(()=>rmSync(dir,{recursive:true,force:true}))
  const path = join(dir,'test.sqlite')
  const s = openStore(path)
  const {id} = s.create(base)
  const w = s.start()
  s.add(w,id,good)
  s.close()
  const again = openStore(path)
  try {
    assert.equal(again.history(id)[0].reps,8)
    assert.equal(again.history(id)[0].finished_at,null)
    assert.equal(again.add(w,id,good),2)
    again.finish(w)
    assert.equal(again.db.prepare('PRAGMA foreign_keys').get()!.foreign_keys,1)
  } finally { again.close() }
})
