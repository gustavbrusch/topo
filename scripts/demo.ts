import { openStore } from '../src/store.ts'

const s = openStore()
try {
  const barra = s.create({name:'Barra fixa', modality:'calistenia', metric:'reps', equipment:'Barra'})
  const band = s.derive(barra.id,{name:'Barra com elástico', metric:'assistida',equipment:'Barra + elástico'})
  s.derive(barra.id,{name:'Barra com peso', metric:'carga', equipment:'Barra + cinto'})
  const press = s.create({name:'Supino reto', modality:'musculacao', metric:'carga', equipment:'Barra + banco'})
  s.derive(press.id,{name:'Supino inclinado',equipment:'Barra + banco inclinado'})
  const plank = s.create({name:'Prancha',modality:'calistenia',metric:'tempo',equipment:'Solo'})
  console.log('Demonstração em memória • dados fictícios')
  console.table(s.catalog().map(e=>({ID:e.id, Origem:e.parent_id, Exercício:e.name, Registro:e.metric})))
  s.manual(band.id,16)
  for (const reps of [[6,5,4],[6,5,5]]) {
    const w = s.start(78000)
    for (const n of reps) s.add(w,band.id,{reps:n,band:'E1',form:'boa'},'Pegada pronada')
    s.add(w,press.id,{reps:8,added_g:60000,form:'boa'})
    s.add(w,plank.id,{seconds:30,form:'boa'})
    s.finish(w)
  }
  const p = s.suggest(band.id)
  console.log('Barra com elástico • meta manual preservada:',s.goal(band.id)?.total)
  console.log('Sugestão:',p.total,'repetições.',p.reason)
  console.log('Simulando confirmação explícita. Nova meta:',s.accept(band.id,p).total)
  const w = s.start(78000)
  for (const reps of [6,5,4]) s.add(w,band.id,{reps,band:'E2',form:'boa'},'Pegada pronada')
  s.finish(w)
  console.log('Após trocar E1 por E2:',s.suggest(band.id).reason)
  console.log('Séries na barra livre:',s.history(barra.id).length,'• Séries na variação:',s.history(band.id).length)
} finally { s.close() }
