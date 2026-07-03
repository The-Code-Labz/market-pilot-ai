import React, { useEffect, useState } from 'react'
import api from '../services/api.ts'
import { useStore, type Transcript } from '../store/index.ts'

export default function TranscriptsPage() {
  const [url, setUrl] = useState('')
  const [sourceName, setSourceName] = useState('')
  const [tags, setTags] = useState('')
  const [loading, setLoading] = useState(false)
  const [items, setItems] = useState<Transcript[]>([])
  const refreshTick = useStore((s) => s.refreshTick)

  useEffect(() => {
    api.get('/api/transcripts').then((r) => setItems(r.data))
  }, [refreshTick])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await api.post('/api/transcripts', {
        video_url: url,
        source_name: sourceName || undefined,
        tags: tags.split(',').map((t) => t.trim()).filter(Boolean),
      })
      setUrl('')
      setSourceName('')
      setTags('')
      useStore.getState().refresh()
    } catch (err: any) {
      alert(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">YouTube Transcripts</h1>
        <p className="text-zinc-400">Ingest trading education videos and extract lessons.</p>
      </header>

      <form onSubmit={submit} className="card space-y-4">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="md:col-span-2">
            <label className="label">YouTube URL or Video ID</label>
            <input
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              className="input"
              placeholder="https://youtube.com/watch?v=..."
              required
            />
          </div>
          <div>
            <label className="label">Source Name</label>
            <input
              value={sourceName}
              onChange={(e) => setSourceName(e.target.value)}
              className="input"
              placeholder="e.g. Option Alpha"
            />
          </div>
          <div className="md:col-span-3">
            <label className="label">Tags (comma separated)</label>
            <input
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              className="input"
              placeholder="price action, options, risk management"
            />
          </div>
        </div>
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Ingesting...' : 'Ingest Transcript'}
        </button>
      </form>

      <section className="card">
        <h2 className="mb-4 text-lg font-medium">Learned Transcripts ({items.length})</h2>
        <div className="space-y-4">
          {items.map((t) => (
            <article key={t.id} className="rounded-lg border border-zinc-800 bg-zinc-950/50 p-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="font-medium">{t.title || `Video ${t.video_id}`}</h3>
                  <p className="text-sm text-zinc-500">
                    {t.source_name || 'Unknown source'} • {new Date(t.created_at).toLocaleString()}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  {t.tags.map((tag) => (
                    <span key={tag} className="rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-300">
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
              {t.summary && (
                <div className="mt-3 text-sm text-zinc-300">
                  <strong className="text-zinc-100">Summary:</strong> {t.summary}
                </div>
              )}
              {t.key_takeaways.length > 0 && (
                <ul className="mt-3 list-inside list-disc space-y-1 text-sm text-zinc-400">
                  {t.key_takeaways.slice(0, 4).map((k, i) => (
                    <li key={i}>{k}</li>
                  ))}
                </ul>
              )}
            </article>
          ))}
          {items.length === 0 && <p className="text-zinc-500">No transcripts yet. Paste a YouTube URL above to start learning.</p>}
        </div>
      </section>
    </div>
  )
}
