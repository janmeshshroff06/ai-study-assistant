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
  const [status, setStatus] = useState('Upload a lecture file to begin your study session.')
  const [error, setError] = useState('')

  const quizAccuracy = useMemo(() => {
    if (!result || !result.total) return 0
    return Math.round((result.score / result.total) * 100)
  }, [result])

  const activeStep = useMemo(() => {
    if (!docMeta) return 1
    if (!result) return 2
    return 3
  }, [docMeta, result])

  const onUpload = async () => {
    if (!selectedFile) {
      setError('Choose a PDF or text file before uploading.')
      return
    }

    setError('')
    setStatus('Uploading and extracting text...')
    setDocMeta(null)
    setSummary([])
    setQuiz([])
    setMarkedAnswers({})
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
      setStatus('Ready. Review key points, mark answers, and submit results.')
    } catch (uploadError) {
      setError(uploadError.message)
      setStatus('Upload failed.')
    }
  }

  const onMarkAnswer = (index, isCorrect) => {
    setMarkedAnswers((current) => ({
      ...current,
      [index]: isCorrect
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
      responses: quiz.map((item, index) => {
        const hasValue = Object.prototype.hasOwnProperty.call(markedAnswers, index)
        return {
          question: item.question,
          topic: item.topic,
          is_correct: hasValue ? markedAnswers[index] : false
        }
      })
    }

    try {
      const quizResult = await fetchJson(`${API_BASE}/quiz/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })

      setResult(quizResult)
      await refreshRecommendations(payload.user_id)
      setStatus('Session updated. Recommendations now reflect this attempt.')
    } catch (submitError) {
      setError(submitError.message)
      setStatus('Could not submit quiz.')
    }
  }

  return (
    <main className="page">
      <div className="glow glow-left" />
      <div className="glow glow-right" />

      <header className="topbar panel-shell">
        <div className="brand-pill">StudyCopilot</div>
        <nav className="top-links">
          <a href="#workspace">Workspace</a>
          <a href="#summary-panel">Summary</a>
          <a href="#dashboard-panel">Dashboard</a>
        </nav>
        <a className="start-btn" href="#workspace">
          Start Session
        </a>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">AI Study Assistant</p>
          <h1>Turn lectures into a guided study loop.</h1>
          <p>
            Upload notes, get instant summaries, test yourself with generated quizzes, and focus on weak
            topics automatically.
          </p>
          <div className="hero-actions">
            <a className="primary-btn" href="#workspace">
              Open Workspace
            </a>
          </div>
          <div className="kpi-row">
            <div className="kpi-card">
              <span className="kpi-label">Summary bullets</span>
              <strong>{summary.length}</strong>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Quiz questions</span>
              <strong>{quiz.length}</strong>
            </div>
            <div className="kpi-card">
              <span className="kpi-label">Accuracy</span>
              <strong>{quizAccuracy}%</strong>
            </div>
          </div>
        </div>

      </section>

      <section className="panel-shell workspace" id="workspace">
        <div className="stepper">
          {[
            { step: 1, label: 'Upload lecture' },
            { step: 2, label: 'Review + quiz' },
            { step: 3, label: 'Track weak topics' }
          ].map((item) => (
            <div
              className={`step-item ${activeStep >= item.step ? 'step-active' : ''}`}
              key={item.label}
            >
              <span>{item.step}</span>
              <p>{item.label}</p>
            </div>
          ))}
        </div>

        <div className="upload-grid">
          <label className="field">
            <span>User ID</span>
            <input
              value={userId}
              onChange={(event) => setUserId(event.target.value)}
              placeholder="demo-user"
            />
          </label>

          <label className="field">
            <span>Upload PDF or text</span>
            <input
              type="file"
              accept=".pdf,.txt,.md"
              onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
            />
          </label>

          <button className="primary-btn action-btn" type="button" onClick={onUpload}>
            Process Document
          </button>
        </div>

        <p className={`status-line ${error ? 'status-error' : ''}`}>{error || status}</p>

        {docMeta ? (
          <p className="doc-meta">
            Document ID: <code>{docMeta.doc_id}</code> ({docMeta.char_count} chars)
          </p>
        ) : null}
      </section>

      <section className="board">
        <article className="panel-shell card" id="summary-panel">
          <h2>Summary</h2>
          {summary.length === 0 ? (
            <p className="muted">No summary yet.</p>
          ) : (
            <ul className="summary-list">
              {summary.map((point, index) => (
                <li key={`${point}-${index}`}>{point}</li>
              ))}
            </ul>
          )}
        </article>

        <article className="panel-shell card">
          <h2>Quiz</h2>
          {quiz.length === 0 ? (
            <p className="muted">Generate a quiz by uploading a document.</p>
          ) : (
            <>
              <ol className="quiz-list">
                {quiz.map((item, index) => (
                  <li key={`${item.question}-${index}`}>
                    <p className="question">{index + 1}. {item.question}</p>
                    <p className="topic">Topic: {item.topic}</p>
                    <div className="choice-row">
                      <button
                        type="button"
                        className={`choice-btn ${markedAnswers[index] === true ? 'choice-good' : ''}`}
                        onClick={() => onMarkAnswer(index, true)}
                      >
                        I got this right
                      </button>
                      <button
                        type="button"
                        className={`choice-btn ${markedAnswers[index] === false ? 'choice-bad' : ''}`}
                        onClick={() => onMarkAnswer(index, false)}
                      >
                        Need to review
                      </button>
                    </div>
                    <p className="answer">Expected answer: {item.answer}</p>
                  </li>
                ))}
              </ol>
              <button className="primary-btn submit-btn" type="button" onClick={onSubmitQuiz}>
                Submit Quiz Results
              </button>
            </>
          )}
        </article>

        <article className="panel-shell card" id="dashboard-panel">
          <h2>Dashboard</h2>
          {!result ? (
            <p className="muted">Submit a quiz to populate performance insights.</p>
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
            <p className="muted">No recommendation data yet.</p>
          ) : (
            <ul className="recommendation-list">
              {recommendations.map((item, index) => (
                <li key={`${item.topic}-${index}`}>
                  <p>
                    <strong>{item.topic}</strong> ({Math.round(item.accuracy * 100)}% over {item.attempts}{' '}
                    attempts)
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
