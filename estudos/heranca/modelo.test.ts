import test from 'node:test'
import assert from 'node:assert/strict'
import { study, type Draft } from './modelo.ts'

const barra: Draft = { name:'Barra fixa', modality:'calistenia', equipment:'Barra', metric:'reps',
  grip:'pronada', movement:'puxada vertical', laterality:'bilateral', amplitude:'completa',
  muscles:{dorsal:'principal',biceps:'secundario'} }

test('o estudo lê registros v1 sem inventar biomecânica nem perder metas ou séries',t=>{
  const s = study(old=>{
    const x = old.create({name:'Supino',modality:'musculacao',equipment:'Barra',metric:'carga'})
    old.manual(x.id,16)
    const w = old.start()
    old.add(w,x.id,{reps:8,added_g:40500})
    old.finish(w)
  })
  t.after(s.close)
  assert.equal(s.item(1).grip,null)
  assert.deepEqual(s.item(1).muscles,{})
  assert.equal(s.history(1)[0].added_g,40500)
  assert.equal(s.goal(1)?.total,16)
  assert.equal(s.item(1).name,'Supino')
  assert.deepEqual(s.db.prepare('PRAGMA foreign_key_check').all(),[])
})
test('herda da revisão direta, inclusive músculos, e preserva o passado após edição', t=>{
  const s=study()
  t.after(s.close)
  const a=s.create(barra)
  const b=s.derive(a.id,{name:'Supinada',grip:'supinada'})
  const c=s.derive(b.id,{name:'Supinada com peso',metric:'carga',equipment:'Barra + cinto'})
  s.edit(b.id,{grip:'neutra',muscles:{}})
  assert.equal(c.parent_revision_id,b.revision_id)
  assert.equal(s.item(c.id).grip,'supinada')
  assert.deepEqual(s.item(c.id).muscles,barra.muscles)
  assert.equal(s.item(c.id).movement,'puxada vertical')
  assert.deepEqual(s.item(b.id).muscles,{})
  assert.equal(s.item(a.id).grip,'pronada')
  assert.equal(s.source(c.id)?.grip,'supinada')
})
test('limpar, substituir e omitir são operações distintas, com rollback em caso de erro',t=>{
  const s=study()
  t.after(s.close)
  const a=s.create(barra)
  const child=s.derive(a.id,{name:'Variação',grip:null,muscles:{dorsal:'principal'}})
  assert.equal(child.grip,null)
  assert.equal(child.amplitude,barra.amplitude)
  assert.deepEqual(child.muscles,{dorsal:'principal'})
  assert.throws(()=>s.derive(a.id,{name:'Inválida',muscles:{' ':'principal'}}))
  assert.equal(s.db.prepare('SELECT count(*) n FROM exercise').get()!.n,2)
  assert.throws(()=>s.derive(a.id,{name:' BARRA  fixa '}))
})
test('os vínculos têm direção, contexto, inversa e proteção contra ciclos e duplicatas',t=>{
  const s=study()
  t.after(s.close)
  const a=s.create(barra).id
  const b=s.derive(a,{name:'Com elástico',metric:'assistida'}).id
  const c=s.derive(a,{name:'Com cinto',metric:'carga'}).id
  s.link(b,a,'progressao','barra')
  s.link(a,c,'progressao','barra')
  assert.throws(()=>s.link(c,b,'progressao','barra'),/Ciclo/)
  assert.throws(()=>s.link(a,a,'alternativa','parque'))
  s.link(c,b,'progressao','outra trilha')
  s.link(c,a,'alternativa','parque')
  assert.throws(()=>s.link(a,c,'alternativa','parque'))
  assert.deepEqual(s.neighbors(a,'barra').map(x=>x.kind).sort(),['progressao','regressao'])
  assert.equal(s.neighbors(c,'parque')[0].target,a)
  assert.equal(s.neighbors(a,'parque')[0].target,c)
  assert.equal(s.db.prepare('SELECT count(*) n FROM exercise_link').get()!.n,4)
  const d=s.derive(b,{name:'Outra assistida'})
  assert.equal(s.neighbors(d.id,'barra').length,0)
  assert.equal(s.db.prepare('PRAGMA integrity_check').get()!.integrity_check,'ok')
})
test('trocar o modo da série não copia histórico nem permite medidas incompatíveis',t=>{
  const s=study()
  t.after(s.close)
  const a=s.create(barra)
  s.manual(a.id,15)
  const w=s.start()
  s.add(w,a.id,{reps:8})
  const x=s.derive(a.id,{name:'Com elástico',metric:'assistida',equipment:'Barra + elástico'})
  assert.equal(s.goal(x.id),undefined)
  assert.equal(s.history(x.id).length,0)
  assert.throws(()=>s.add(w,x.id,{reps:8,added_g:5000}))
  s.add(w,x.id,{reps:6,band:'E1'})
  s.finish(w)
  assert.equal(s.history(x.id)[0].band,'E1')
  assert.equal(s.history(a.id).length,1)
})
