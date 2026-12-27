import {createInterface} from 'node:readline'
import {mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {openStore} from '../src/store.ts'
import type {Metric, SetInput} from '../src/progression.ts'

const memory = process.argv.includes('--temporario')
const folder = new URL('../data/',import.meta.url)
if (!memory) mkdirSync(folder,{recursive:true})
const path = memory ? ':memory:' : fileURLToPath(new URL('laboratorio.sqlite',folder))
const s = openStore(path)
const reader = createInterface({input:process.stdin,output:process.stdout,terminal:!!process.stdin.isTTY})
const lines = reader[Symbol.asyncIterator]()
const end = Symbol()
async function ask(prompt:string, fallback = '') {
  process.stdout.write(prompt+(fallback ? ' ['+fallback+']' : '')+' > ')
  const line = await lines.next()
  if (line.done) throw end
  return line.value.trim() || fallback
}
async function number(prompt:string) {
  const n = Number(await ask(prompt))
  if (!Number.isSafeInteger(n) || n<1) throw Error('Digite um inteiro positivo.')
  return n
}
async function grams(prompt:string, optional = false) {
  const value = (await ask(prompt+' em kg'+(optional?' (opcional)':''))).replace(',','.')
  if (!value && optional) return null
  if (!/^\d+(\.\d{1,3})?$/.test(value) || Number(value)<=0) throw Error('Peso inválido. Exemplo válido 2,5 kg (digite 2,5).')
  return Math.round(Number(value)*1000)
}
async function choose() { return s.item(await number('ID do exercício')) }
function list() {
  console.table(s.catalog().map(e=>({ID:e.id,Base:e.parent_id,Exercício:e.name,Modalidade:e.modality,Medida:e.metric,Equipamento:e.equipment})))
}
async function history() {
  const e = await choose()
  const rows = s.history(e.id)
  if (!rows.length) return console.log('Nenhuma série registrada nesta variação.')
  for (const row of rows) {
    const effort = row.reps ? row.reps+' reps' : row.seconds+' s'
    const load = row.added_g ? 'carga '+Number(row.added_g)/1000+' kg' :
      row.assistance_g ? 'assistência '+Number(row.assistance_g)/1000+' kg' : row.band
    console.log(['#'+row.workout_id,row.started_at+' UTC',row.finished_at?'concluída':'aberta',
      row.name,'série '+row.position,effort,load,row.setup,row.form].filter(Boolean).join(' • '))
  }
}
async function register(derived: boolean) {
  const parent = derived ? await choose() : undefined
  const name = await ask('Nome novo')
  const modality = await ask('calistenia ou musculacao',parent?.modality ?? 'calistenia') as 'calistenia'|'musculacao'
  const metric = await ask('reps, carga, assistida ou tempo',parent?.metric ?? 'reps') as Metric
  const equipment = await ask('Equipamento',parent?.equipment ?? 'Nenhum')
  const instructions = await ask('Instruções opcionais',parent?.instructions)
  const data = {name,modality,metric,equipment,instructions}
  const row = parent ? s.derive(parent.id,data) : s.create(data)
  console.log('Salvo como #'+row.id+' • '+row.name)
}
function active() {
  return s.db.prepare('SELECT id FROM workout WHERE finished_at IS NULL ORDER BY id DESC LIMIT 1').get()?.id as number | undefined
}
async function record(w:number) {
  const e = await choose()
  const existing = s.history(e.id).find(h=>h.workout_id===w)
  const setup = existing ? String(existing.setup) : await ask('Configuração desta sessão (opcional)')
  const set:SetInput = e.metric==='tempo' ? {seconds:await number('Segundos')} : {reps:await number('Repetições')}
  if (e.metric==='carga') set.added_g = (await grams('Carga externa'))!
  if (e.metric==='assistida') {
    const band = await ask('Identificador do elástico ou Enter para contrapeso')
    if (band) set.band = band
    else set.assistance_g = (await grams('Contrapeso'))!
  }
  set.form = await ask('boa, parcial ou nao_avaliada','nao_avaliada') as SetInput['form']
  console.log('Série salva #'+s.add(w,e.id,set,setup))
}
async function targets() {
  const e = await choose()
  const unit = e.metric==='tempo' ? 'segundos' : 'repetições'
  const p = s.suggest(e.id)
  console.log('Meta atual em '+unit+':',s.goal(e.id)?.total ?? 'sem meta')
  console.log(p.reason)
  if (p.total!==null) console.log('Sugestão para a sessão inteira:',p.total,unit)
  const action = await ask('M para definir manualmente'+(p.total!==null?', A para aceitar':'')+' ou Enter para manter')
  if (action.toLowerCase()==='m') s.manual(e.id,await number('Total de '+unit))
  else if (p.total!==null && action.toLowerCase()==='a') s.accept(e.id,p)
  console.log('Meta em vigor:',s.goal(e.id)?.total ?? 'sem meta')
}
console.log('Treino local • laboratório •',path)
try {
  list()
  while (true) {
    try {
      const w = active()
      console.log('\n1 Listar   2 Criar   3 Derivar   4 Histórico   5 Metas   0 Sair')
      console.log(w ? 'Sessão #'+w+' em andamento • 7 Salvar série   8 Encerrar sessão' : '6 Iniciar sessão')
      const key = await ask('Opção')
      if (key==='0') break
      if (key==='1') list()
      else if (key==='2' || key==='3') await register(key==='3')
      else if (key==='4') await history()
      else if (key==='5') await targets()
      else if (key==='6' && !w) s.start(await grams('Peso corporal',true))
      else if (key==='7' && w) await record(w)
      else if (key==='8' && w) { s.finish(w); console.log('Sessão salva.') }
      else console.log('Escolha uma opção do menu.')
    } catch (err) {
      if (err===end) break
      console.log('Não foi possível concluir.',err instanceof Error ? err.message : err)
    }
  }
} finally { reader.close(); s.close() }
