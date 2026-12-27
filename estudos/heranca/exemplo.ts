import {study} from './modelo.ts'

const s=study()
try {
  const base=s.create({
    name:'Barra fixa',equipment:'Barra',modality:'calistenia',metric:'reps',
    movement:'puxada vertical',grip:'pronada',laterality:'bilateral',amplitude:'completa',
    muscles:{dorsal:'principal',biceps:'secundario'}
  })
  const band=s.derive(base.id,{name:'Barra com elástico',equipment:'Barra + elástico',metric:'assistida'})
  const belt=s.derive(base.id,{name:'Barra com carga',equipment:'Barra + cinto',metric:'carga'})
  const neutral=s.derive(base.id,{name:'Barra neutra',grip:'neutra',equipment:'Barra paralela'})
  const press=s.create({name:'Supino reto',equipment:'Banco + barra',modality:'musculacao',
    metric:'carga',movement:'empurrar horizontal',laterality:'bilateral'})
  s.derive(press.id,{name:'Supino inclinado',equipment:'Banco inclinado + barra',movement:'empurrar inclinado'})
  s.link(band.id,base.id,'progressao','minha trilha')
  s.link(base.id,belt.id,'progressao','minha trilha')
  s.link(base.id,neutral.id,'alternativa','parque')

  console.log('1. Identidades e configurações na criação')
  console.table(s.catalog().map(e=>({id:e.id,nome:e.name,base:e.parent_id,origem:e.parent_revision_id,
    movimento:e.movement,pegada:e.grip,medida:e.metric})))
  console.log('2. Trilha pessoal vista da barra fixa')
  console.table(s.neighbors(base.id,'minha trilha'))
  console.log('3. Opções no parque')
  console.table(s.neighbors(base.id,'parque'))
  const w=s.start()
  s.add(w,band.id,{reps:6,band:'E1',form:'boa'})
  s.finish(w)
  console.log('4. Séries • base',s.history(base.id).length,'• com elástico',s.history(band.id).length)
  const updated=s.edit(base.id,{amplitude:'parcial'})
  console.log('5. Teste fictício de edição da amplitude na base')
  console.table([updated,s.source(band.id)!,s.item(band.id)].map(r=>({
    exercício:r.name,revisão:r.revision_id,amplitude:r.amplitude,origem:r.parent_revision_id
  })))
} finally { s.close() }
