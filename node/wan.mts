import { setTimeout as sleep } from 'node:timers/promises'

type Job = { task_id?: string; status?: string; video_url?: string; refund_status?: string }

export async function batch(prompts: string[], key: string, send = fetch,
                            wait: (ms: number) => Promise<void> = sleep) {
  if (!key || !prompts.length || prompts.some(p => !p.trim())) {
    throw new Error('Set CLIPRELAY_API_KEY and pass one quoted prompt per clip')
  }
  const ids: string[] = []
  const request = (path: string, body?: string) => send('https://cliprelayai.com/v1/' + path, {
    method: body ? 'POST' : 'GET', body, redirect: 'error',
    signal: AbortSignal.timeout(120_000),
    headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
  })

  // Submit once per prompt. Keep the IDs even if a later submission fails.
  for (const prompt of prompts) {
    const r = await request('video/generations', JSON.stringify({
      model: 'wan-3.0', resolution: '480p', duration: 5, aspect_ratio: '16:9', prompt,
    }))
    if (!r.ok) throw new Error('Submit HTTP ' + r.status)
    const { task_id }: Job = await r.json()
    if (!task_id) throw new Error('Missing task ID')
    ids.push(task_id)
    console.error(ids.length, task_id)
  }

  async function poll(id: string) {
    let delay = 2000
    for (let attempt = 0; attempt < 60; attempt++) {
      const r = await request('tasks/' + encodeURIComponent(id))
      if (r.ok) {
        const job: Job = await r.json()
        if (job.status === 'failed') throw new Error('Generation failed. Refund ' + job.refund_status)
        if (job.status === 'completed') {
          if (!job.video_url) throw new Error('Missing video URL')
          return job.video_url
        }
      } else if (r.status !== 429 && r.status < 500) {
        throw new Error('Poll HTTP ' + r.status)
      } else {
        await r.body?.cancel()
      }
      const retry = r.headers.get('Retry-After') ?? '0'
      const ms = Number.isFinite(+retry) ? +retry * 1000 : Date.parse(retry) - Date.now()
      await wait(Math.max(delay, ms || 0))
      delay = Math.min(30_000, delay * 2)
    }
    throw new Error('Poll limit reached. Resume with the same ID')
  }

  let failures = 0
  for (const id of ids) {
    try {
      console.log(id, await poll(id))
    } catch (error) {
      console.error(id, String(error))
      failures++
    }
  }
  return failures
}

if (import.meta.main) {
  process.exitCode = await batch(process.argv.slice(2), process.env.CLIPRELAY_API_KEY ?? '') ? 1 : 0
}
