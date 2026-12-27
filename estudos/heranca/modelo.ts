import {readFileSync} from 'node:fs'
import {openStore} from '../../src/store.ts'

type V1 = ReturnType<typeof openStore>
type Muscles = Record<string,'principal'|'secundario'|'estabilizador'>
type Profile = {
  movement?:string|null, grip?:string|null, amplitude?:string|null,
  laterality?:'bilateral'|'unilateral'|'alternada'|null, muscles?:Muscles
}
export type Draft = Parameters<V1['create']>[0] & Profile
type Saved = ReturnType<V1['item']> & Required<Profile>
const clean = (s:string)=>s.normalize('NFC').trim().replace(/\s+/g,' ')
const key = (s:string)=>clean(s).toLowerCase()
const optional = (s?:string|null)=>s==null ? null : clean(s)

export function study(seed?: (previous:V1)=>void) {
  // Este módulo jamais recebe o caminho de um banco pessoal.
  const v1=openStore(':memory:')
  const db=v1.db
  function write<T>(fn:()=>T) {
    db.exec('BEGIN IMMEDIATE')
    try {
      const result=fn()
      db.exec('COMMIT')
      return result
    } catch(err) {
      db.exec('ROLLBACK')
      throw err
    }
  }
  try {
    seed?.(v1)
    write(()=>db.exec(readFileSync(new URL('./002.sql',import.meta.url),'utf8')))
  } catch(err) {
    v1.close()
    throw err
  }

  function revision(id:number):Saved {
    const r=db.prepare(`SELECT r.exercise_id AS id,r.id AS revision_id,e.parent_revision_id,
      p.exercise_id AS parent_id,r.name,r.modality,r.metric,r.equipment,r.instructions,
      r.movement,r.grip,r.amplitude,r.laterality
      FROM revision r JOIN exercise e ON e.id=r.exercise_id
      LEFT JOIN revision p ON p.id=e.parent_revision_id WHERE r.id=?`).get(id)
    if (!r) throw Error('Revisão inexistente')
    const muscles=Object.fromEntries(db.prepare('SELECT muscle,role FROM revision_muscle WHERE revision_id=? ORDER BY muscle')
      .all(id).map(row=>[row.muscle,row.role]))
    return {...r,muscles} as Saved
  }
  const item=(id:number)=>revision(v1.item(id).revision_id)
  function source(id:number) {
    const parent=item(id).parent_revision_id
    return parent===null ? null : revision(parent)
  }
  // O catálogo do laboratório é pequeno. Validar nomes em JS dá suporte a acentos.
  function save(data:Draft,parent:number|null,existing?:number) {
    const name=clean(data.name)
    if (v1.catalog().some(r=>r.id!==existing && key(r.name)===key(name))) throw Error('Nome em uso')
    const id=existing ?? Number(db.prepare('INSERT INTO exercise(parent_revision_id) VALUES(?)').run(parent).lastInsertRowid)
    const rev=db.prepare(`INSERT INTO revision(exercise_id,name,modality,metric,equipment,instructions,
      movement,grip,amplitude,laterality) VALUES(?,?,?,?,?,?,?,?,?,?)`)
      .run(id,name,data.modality,data.metric,clean(data.equipment),data.instructions?.trim()??'',
        optional(data.movement),optional(data.grip),optional(data.amplitude),data.laterality??null).lastInsertRowid
    const insert=db.prepare('INSERT INTO revision_muscle(revision_id,muscle,role) VALUES(?,?,?)')
    for(const [muscle,role] of Object.entries(data.muscles??{})) insert.run(rev,key(muscle),role)
    return revision(Number(rev))
  }
  const create=(data:Draft)=>write(()=>save(data,null))
  const derive=(id:number,overrides:Partial<Draft>&{name:string})=>write(()=>{
    const parent=item(id)
    return save({...parent,...overrides},parent.revision_id)
  })
  const edit=(id:number,changes:Partial<Draft>)=>write(()=>save({...item(id),...changes},null,id))
  function link(from:number,to:number,kind:'progressao'|'alternativa',context:string) {
    if(kind==='alternativa' && from>to) [from,to]=[to,from]
    db.prepare('INSERT INTO exercise_link(source,target,kind,context) VALUES(?,?,?,?)').run(from,to,kind,key(context))
  }
  function neighbors(id:number,context:string) {
    return db.prepare(`SELECT n.kind,n.target,c.name FROM neighbors n JOIN catalog c ON c.id=n.target
      WHERE n.source=? AND n.context=? ORDER BY n.kind,c.name`).all(id,key(context))
  }
  return {...v1,create,derive,edit,item,source,revision,link,neighbors,catalog:()=>v1.catalog().map(row=>revision(row.revision_id))}
}
