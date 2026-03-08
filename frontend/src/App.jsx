import { useMemo, useState } from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api'

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options)
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const data = await response.json()
      if (data?.detail) {
        message = data.detail
      }
    } catch {
      // Keep default message when body is not JSON.
    }
    throw new Error(message)
  }
  return response.json()
}

function App() {
  const [userId, setUserId] = useState('demo-user')
  const [selectedFile, setSelectedFile] = useState(null)
  const [docMeta, setDocMeta] = useState(null)
  const [summary, setSummary] = useState([])
  const [quiz, setQuiz] = useState([])
  const [markedAnswers, setMarkedAnswers] = useState({})
  const [result, setResult] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [status, setStatus] = useState('Upload a file to begin.')
  const [error, setError] = useState('')

  const quizAccuracy = useMemo(() => {
    if (!result || !result.total) return 0
    return Math.round((result.score / result.total) * 100)
  }, [result])

  const onUpload = async () => {
    if (!selectedFile) {
      setError('Choose a PDF or text file before uploading.')
      return
    }
    setError('')
    setStatus('Uploading and extracting text...')
    setResult(null)
    setRecommendations([])

    const formData = new FormData()
    formData.append('file', selectedFile)
    formData.append('user_id', userId || 'demo-user')

    try {
      const uploaded = await fetchJson(`${API_BASE}/upload`, {
        method: 'POST',
        body: formData
      })
      setDocMeta(uploaded)
      setStatus('Generating summary and quiz...')

      const [summaryData, quizData] = await Promise.all([
        fetchJson(`${API_BASE}/summary/${uploaded.doc_id}`),
        fetchJson(`${API_BASE}/quiz/${uploaded.doc_id}`, { method: 'POST' })
      ])

      setSummary(summaryData.bullets ?? [])
      setQuiz(quizData.questions ?? [])
      setMarkedAnswers({})
      setStatus('Ready. Review the summary and complete the quiz.')
    } catch (uploadError) {
      setError(uploadError.message)
      setStatus('Upload failed.')
    }
  }

  const onToggleAnswer = (index, checked) => {
    setMarkedAnswers((current) => ({
      ...current,
      [index]: checked
    }))
  }

  const refreshRecommendations = async (activeUserId) => {
    const recommendationData = await fetchJson(`${API_BASE}/recommendations/${activeUserId}`)
    setRecommendations(recommendationData.focus_topics ?? [])
  }

  const onSubmitQuiz = async () => {
    if (!docMeta || quiz.length === 0) {
      setError('Generate a quiz first.')
      return
    }
    setError('')
    setStatus('Scoring quiz and updating weak-topic predictions...')

    const payload = {
      user_id: userId || 'demo-user',
      doc_id: docMeta.doc_id,
      responses: quiz.map((item, index) => ({
        question: item.question,
        topic: item.topic,
        is_correct: Boolean(markedAnswers[index])
      }))
    }

    try {
      const quizResult = await fetchJson(`${API_BASE}/quiz/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })

      setResult(quizResult)
      await refreshRecommendations(payload.user_id)
      setStatus('Updated. Recommendations now reflect this quiz attempt.')
    } catch (submitError) {
      setError(submitError.message)
      setStatus('Could not submit quiz.')
    }
  }

  return (
    <main className="app-shell">
      <header className="hero">
        <p className="eyebrow">AI Study Assistant</p>
        <h1>Learn faster with summary, quiz, and mastery signals.</h1>
        <p className="subcopy">
          Upload lecture notes or PDFs and get an instant study loop with weak-topic detection.
        </p>
      </header>

      <section className="panel upload-panel">
        <div className="field">
          <label htmlFor="userId">User ID</label>
          <input
            id="userId"
            value={userId}
            onChange={(event) => setUserId(event.target.value)}
            placeholder="demo-user"
          />
        </div>
        <div className="field">
          <label htmlFor="fileInput">Upload PDF or text</label>
          <input
            id="fileInput"
            type="file"
            accept=".pdf,.txt,.md"
            onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
          />
        </div>
        <button type="button" onClick={onUpload}>
          Process Document
        </button>
        <p className="status">{status}</p>
        {error ? <p className="error">{error}</p> : null}
        {docMeta ? (
          <p className="meta">
            Document ID: <code>{docMeta.doc_id}</code> ({docMeta.char_count} chars)
          </p>
        ) : null}
      </section>

      <section className="grid">
        <article className="panel">
          <h2>Summary</h2>
          {summary.length === 0 ? (
            <p className="empty">No summary yet.</p>
          ) : (
            <ul>
              {summary.map((point, index) => (
                <li key={`${point}-${index}`}>{point}</li>
              ))}
            </ul>
          )}
        </article>

        <article className="panel">
          <h2>Quiz</h2>
          {quiz.length === 0 ? (
            <p className="empty">Generate a quiz by uploading a document.</p>
          ) : (
            <>
              <ol className="quiz-list">
                {quiz.map((item, index) => (
                  <li key={`${item.question}-${index}`}>
                    <p>{item.question}</p>
                    <p className="topic">Topic: {item.topic}</p>
                    <label className="checkbox-row">
                      <input
                        type="checkbox"
                        checked={Boolean(markedAnswers[index])}
                        onChange={(event) => onToggleAnswer(index, event.target.checked)}
                      />
                      I answered this correctly
                    </label>
                    <p className="answer">Expected answer: {item.answer}</p>
                  </li>
                ))}
              </ol>
              <button type="button" onClick={onSubmitQuiz}>
                Submit Quiz Results
              </button>
            </>
          )}
        </article>

        <article className="panel">
          <h2>Dashboard</h2>
          {!result ? (
            <p className="empty">Submit a quiz to populate performance insights.</p>
          ) : (
            <div className="metrics">
              <p>
                Score: <strong>{result.score}</strong> / {result.total}
              </p>
              <p>
                Accuracy: <strong>{quizAccuracy}%</strong>
              </p>
              <div className="bar-track" aria-label="accuracy bar">
                <div className="bar-fill" style={{ width: `${quizAccuracy}%` }} />
              </div>
            </div>
          )}

          <h3>Focus Topics</h3>
          {recommendations.length === 0 ? (
            <p className="empty">No recommendation data yet.</p>
          ) : (
            <ul className="recommendation-list">
              {recommendations.map((item, index) => (
                <li key={`${item.topic}-${index}`}>
                  <p>
                    <strong>{item.topic}</strong> ({Math.round(item.accuracy * 100)}% over{' '}
                    {item.attempts} attempts)
                  </p>
                  <p>{item.recommendation}</p>
                </li>
              ))}
            </ul>
          )}
        </article>
      </section>
    </main>
  )
}

export default App
