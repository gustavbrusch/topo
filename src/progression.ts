export type Metric = 'reps' | 'tempo' | 'assistida' | 'carga'
export type SetInput = {
  reps?: number, seconds?: number, added_g?: number, band?: string,
  assistance_g?: number, form?: 'boa' | 'parcial' | 'nao_avaliada'
}
export type Sample = {
  id: number, setup: string, body_g: number | null, sets: SetInput[]
}
export type Proposal = { total: number | null, reason: string }

// Histórico do mais recente para o mais antigo, sempre da mesma revisão.
export function propose(metric: Metric, samples: Sample[]): Proposal {
  const wait = (reason: string) => ({ total: null, reason })
  if (samples.length < 2) return wait('São necessárias duas sessões concluídas nesta versão do exercício.')
  const [now, before] = samples
  if (!now.sets.length || now.sets.length !== before.sets.length)
    return wait('A quantidade de séries mudou.')
  if (now.setup !== before.setup || now.body_g !== before.body_g)
    return wait('As condições registradas mudaram.')
  for (const [i, set] of now.sets.entries()) {
    const prev = before.sets[i]
    if (set.form !== 'boa' || prev.form !== 'boa')
      return wait('A execução precisa estar marcada como boa nas duas sessões.')
    if (set.band !== prev.band || set.added_g !== prev.added_g || set.assistance_g !== prev.assistance_g)
      return wait('A assistência ou carga mudou.')
  }
  const sum = (sample: Sample) => sample.sets.reduce((n,s) => n + (s.reps ?? s.seconds ?? 0), 0)
  const recent = sum(now)
  if (recent < sum(before)) return wait('O total caiu. Revise o histórico antes de alterar a meta.')
  const unit = metric === 'tempo' ? 's' : 'reps'
  return {
    total: recent + 1,
    reason: 'Sessões #' + before.id + ' e #' + now.id + ' com execução boa, mesmas condições registradas e totais de ' +
      sum(before) + ' e ' + recent + ' ' + unit + '. Experimento de +1 no total, mantendo as condições.'
  }
}
