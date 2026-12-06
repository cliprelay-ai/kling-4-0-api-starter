import test from 'node:test'
import assert from 'node:assert/strict'
import { batch } from './wan.mts'

test('two submissions, exponential GET backoff and one failed task', async () => {
  const delays: number[] = []
  const paths: string[] = []
  const replies = [
    Response.json({task_id:'a'}), Response.json({task_id:'b'}),
    new Response(null, {status:429}), Response.json({status:'in_progress'}),
    Response.json({status:'completed',video_url:'movie'}),
    Response.json({status:'failed',refund_status:'refunded'}),
  ]
  const send: typeof fetch = async (url, init) => {
    paths.push(String(url).split('/v1/')[1])
    if (init?.method === 'POST') {
      const body = JSON.parse(String(init.body))
      assert.equal(body.model, 'wan-3.0')
      assert.equal(body.resolution, '480p')
    }
    return replies.shift()!
  }
  assert.equal(await batch(['pan','zoom'], 'mock', send, async ms => { delays.push(ms) }), 1)
  assert.deepEqual(delays, [2000,4000])
  assert.deepEqual(paths, ['video/generations','video/generations','tasks/a','tasks/a','tasks/a','tasks/b'])
})

test('never replay an uncertain POST', async () => {
  let calls = 0
  await assert.rejects(batch(['pan'], 'mock', async () => {
    calls++
    throw new Error('timeout')
  }), /timeout/)
  assert.equal(calls, 1)
})
