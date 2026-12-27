import { DatabaseSync } from 'node:sqlite'
import { readFileSync } from 'node:fs'
import { propose, type SetInput, type Sample, type Metric } from './progression.ts'

type Exercise = {
  name: string, modality: 'musculacao' | 'calistenia', metric: Metric,
  equipment: string, instructions?: string
}
type Item = Exercise & {
  id: number, revision_id: number, parent_id: number | null, parent_revision_id: number | null
}
type Goal = { total: number, origin: 'manual' | 'aceita', reason: string }

export function openStore(path = ':memory:') {
  const db = new DatabaseSync(path)
  function atomic<T>(fn: () => T): T {
    db.exec('BEGIN IMMEDIATE')
    try {
      const result = fn()
      db.exec('COMMIT')
      return result
    } catch (err) {
      db.exec('ROLLBACK')
      throw err
    }
  }
  try {
    db.exec('PRAGMA foreign_keys=ON; PRAGMA busy_timeout=3000; PRAGMA synchronous=FULL;')
    atomic(() => {
      const version = db.prepare('PRAGMA user_version').get()!.user_version
      if (version === 0) db.exec(readFileSync(new URL('../db/001.sql', import.meta.url), 'utf8'))
      else if (version !== 1) throw Error('Versão de banco desconhecida')
    })
  } catch (err) {
    db.close()
    throw err
  }
  const catalog = () => db.prepare('SELECT * FROM catalog ORDER BY id').all() as unknown as Item[]
  function item(id: number): Item {
    const row = db.prepare('SELECT * FROM catalog WHERE id=?').get(id)
    if (!row) throw Error('Exercício inexistente')
    return row as unknown as Item
  }
  function revise(id: number, data: Exercise) {
    const clean = (s: string) => s.normalize('NFC').trim().replace(/\s+/g, ' ')
    const name = clean(data.name)
    if (catalog().some(r => r.id !== id && r.name.toLowerCase() === name.toLowerCase()))
      throw Error('Nome em uso. Escolha outro nome para a variação.')
    db.prepare('INSERT INTO revision(exercise_id,name,modality,metric,equipment,instructions) VALUES(?,?,?,?,?,?)')
      .run(id,name,data.modality,data.metric,clean(data.equipment),data.instructions?.trim() ?? '')
    return item(id)
  }
  function insert(data: Exercise, parent: number | null) {
    const id = db.prepare('INSERT INTO exercise(parent_revision_id) VALUES(?)').run(parent).lastInsertRowid
    return revise(Number(id),data)
  }
  const create = (data: Exercise) => atomic(() => insert(data,null))
  const derive = (id: number, changes: Partial<Exercise> & {name: string}) => atomic(() => {
    const base = item(id)
    return insert({...base,...changes},base.revision_id)
  })
  const edit = (id: number, changes: Partial<Exercise>) => atomic(() => revise(id,{...item(id),...changes}))

  function start(bodyG: number | null = null) {
    return Number(db.prepare('INSERT INTO workout(body_g) VALUES(?)').run(bodyG).lastInsertRowid)
  }
  function add(workout: number, id: number, set: SetInput, setup = '') {
    return atomic(() => {
      const rev = item(id).revision_id
      const existing = db.prepare('SELECT e.* FROM entry e JOIN revision r ON r.id=e.revision_id WHERE e.workout_id=? AND r.exercise_id=?').get(workout,id)
      if (existing && (existing.revision_id !== rev || existing.setup !== setup.trim()))
        throw Error('Mantenha a revisão e a configuração deste exercício até encerrar a sessão.')
      const entry = existing?.id ?? db.prepare('INSERT INTO entry(workout_id,revision_id,setup) VALUES(?,?,?)')
        .run(workout,rev,setup.trim()).lastInsertRowid
      const pos = db.prepare('SELECT coalesce(max(position),0)+1 AS pos FROM workout_set WHERE entry_id=?').get(entry)!.pos
      db.prepare('INSERT INTO workout_set(entry_id,position,reps,seconds,added_g,band,assistance_g,form) VALUES(?,?,?,?,?,?,?,?)')
        .run(entry,pos,set.reps ?? null,set.seconds ?? null,set.added_g ?? null,set.band?.trim() ?? null,
          set.assistance_g ?? null,set.form ?? 'nao_avaliada')
      return Number(pos)
    })
  }
  function finish(workout: number) {
    const result = db.prepare(`UPDATE workout SET finished_at=CURRENT_TIMESTAMP
      WHERE id=? AND finished_at IS NULL AND EXISTS (
        SELECT 1 FROM entry e JOIN workout_set s ON s.entry_id=e.id WHERE e.workout_id=workout.id)`).run(workout)
    if (!result.changes) throw Error('Sessão vazia, inexistente ou encerrada')
  }
  const history = (id: number) => db.prepare(`SELECT w.id AS workout_id,w.started_at,w.finished_at,w.body_g,
    r.name,r.metric,r.id AS revision_id,e.setup,s.* FROM workout w JOIN entry e ON e.workout_id=w.id
    JOIN revision r ON e.revision_id=r.id JOIN workout_set s ON e.id=s.entry_id
    WHERE r.exercise_id=? ORDER BY w.id DESC,s.position`).all(id)

  function suggest(id: number) {
    const ex = item(id)
    const sessions = db.prepare(`SELECT w.id,w.body_g,e.id AS entry_id,e.setup FROM entry e
      JOIN workout w ON w.id=e.workout_id WHERE e.revision_id=? AND w.finished_at IS NOT NULL
      ORDER BY w.id DESC LIMIT 2`).all(ex.revision_id)
    const sets = db.prepare('SELECT * FROM workout_set WHERE entry_id=? ORDER BY position')
    const samples = sessions.map(s => ({...s,sets:sets.all(s.entry_id)})) as unknown as Sample[]
    const lastGoal = db.prepare('SELECT max(id) AS id FROM goal WHERE revision_id=?').get(ex.revision_id)!.id
    return {...propose(ex.metric,samples),revision:ex.revision_id,lastGoal}
  }
  const goal = (id: number) => db.prepare('SELECT total,origin,reason FROM goal WHERE revision_id=? ORDER BY id DESC LIMIT 1')
    .get(item(id).revision_id) as Goal | undefined
  function saveGoal(id: number, total: number, origin: Goal['origin'], reason: string) {
    db.prepare('INSERT INTO goal(revision_id,total,origin,reason) VALUES(?,?,?,?)')
      .run(item(id).revision_id,total,origin,reason)
    return goal(id)!
  }
  const manual = (id: number, total: number) => atomic(() => saveGoal(id,total,'manual','Definida pelo usuário'))
  const accept = (id: number, expected: ReturnType<typeof suggest>) => atomic(() => {
    const fresh = suggest(id)
    if (fresh.total === null || fresh.total !== expected.total || fresh.reason !== expected.reason ||
        fresh.revision !== expected.revision || fresh.lastGoal !== expected.lastGoal)
      throw Error('Sugestão ausente ou desatualizada')
    return saveGoal(id,fresh.total,'aceita',fresh.reason)
  })
  return {db,close: () => db.close(),catalog,item,create,derive,edit,start,add,finish,history,goal,manual,suggest,accept}
}
