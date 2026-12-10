import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Terminal,
  Shield,
  Search,
  BookOpen,
  KeyRound,
  LockKeyhole,
  Network,
  Fingerprint,
  FileCheck2,
  Cpu,
  X,
} from 'lucide-react'

import { useCatalog } from '../context/CatalogContext.jsx'
import { lessons } from '../components/layout/lessons.js'
import AlgorithmCard from '../components/dashboard/AlgorithmCard.jsx'

const chapters = [
  {
    id: 1,
    title: 'Introduction to Cryptography',
    description: 'Security fundamentals, classical encryption and cryptanalysis.',
    icon: BookOpen,
  },
  {
    id: 2,
    title: 'Symmetric Key Cryptography',
    description: 'Stream ciphers, block ciphers, DES, AES and encryption modes.',
    icon: LockKeyhole,
  },
  {
    id: 3,
    title: 'Asymmetric Cryptography',
    description: 'RSA, Diffie-Hellman, ElGamal, ECC and key management.',
    icon: KeyRound,
  },
  {
    id: 4,
    title: 'Hashing and Digital Signatures',
    description: 'SHA algorithms, MAC, HMAC and digital signatures.',
    icon: FileCheck2,
  },
  {
    id: 5,
    title: 'Authentication and Access Control',
    description: 'Passwords, MFA, authorization, RBAC and security systems.',
    icon: Fingerprint,
  },
  {
    id: 6,
    title: 'Application and Transport Security',
    description: 'PGP, S/MIME, TLS, SSH, Kerberos and OAuth.',
    icon: Shield,
  },
  {
    id: 7,
    title: 'Network and Wireless Security',
    description: 'IPSec, IKE, WPA2, WPA3 and 5G network security.',
    icon: Network,
  },
  {
    id: 8,
    title: 'Emerging Cryptography',
    description: 'Post-quantum cryptography and lightweight security.',
    icon: Cpu,
  },
]

const lessonChapter = (lesson) => lesson.chapter || 1

export default function Dashboard() {
  const {
    status,
    error,
    units,
    visibleUnits,
    query,
    setQuery,
    reload,
  } = useCatalog()

  const [selectedChapter, setSelectedChapter] = useState(null)

  const chapterCounts = useMemo(() => {
    return chapters.map((chapter) => ({
      ...chapter,
      count: lessons.filter(
        (lesson) => lessonChapter(lesson) === chapter.id
      ).length,
    }))
  }, [])

  const fallbackLessons = lessons.filter((lesson) => {
    const matchesSearch =
      `${lesson.name} ${lesson.description}`
        .toLowerCase()
        .includes(query.toLowerCase())

    const matchesChapter =
      selectedChapter === null ||
      lessonChapter(lesson) === selectedChapter

    return matchesSearch && matchesChapter
  })

  const filteredUnits = useMemo(() => {
    if (selectedChapter === null) return visibleUnits

    const chapterSlugs = new Set(
      lessons
        .filter((lesson) => lessonChapter(lesson) === selectedChapter)
        .map((lesson) => lesson.slug)
    )

    return visibleUnits
      .map((unit) => ({
        ...unit,
        algorithms: unit.algorithms.filter((algorithm) =>
          chapterSlugs.has(algorithm.slug)
        ),
      }))
      .filter((unit) => unit.algorithms.length > 0)
  }, [visibleUnits, selectedChapter])

  return (
    <div className="course-home">
      <div className="panel-bar">
        <span>
          <BookOpen size={15} /> Course overview
        </span>
        <span className="bar-meta">LEARN BY DOING</span>
      </div>

      <div className="course-home-scroll">

        {/* HERO SECTION */}
        <section className="course-hero">
          <div>
            <p className="eyebrow">
              <span className="live-dot" />
              YOUR NEXT DISCOVERY STARTS HERE
            </p>

            <h1>
              Keep it secret.<br />
              <span>Crack the code.</span>
            </h1>

            <p className="hero-description">
              Go from curious to cryptographer. Explore the theory,
              experiment with real ciphers, and watch every calculation
              come to life.
            </p>

            <Link
              className="pixel-button yellow-button hero-cta"
              to="/algorithms/caesar"
            >
              Start learning <ArrowRight size={18} />
            </Link>

            <div className="hero-facts">
              <span>
                <BookOpen size={14} /> {lessons.length} interactive labs
              </span>
              <span>
                <Terminal size={14} /> Step-by-step results
              </span>
            </div>
          </div>

          <div
            className="cipher-art"
            aria-label="Caesar cipher example"
          >
            <div className="art-window-bar">
              <i /><i /><i />
              <span>caesar.lab</span>
              <Shield size={14} />
            </div>

            <div className="art-content">
              <p>// A little shift. A new perspective.</p>

              <span className="art-label">PLAINTEXT</span>

              <div className="art-letters">
                {'HELLO'.split('').map((letter, i) => (
                  <span key={i}>{letter}</span>
                ))}
              </div>

              <div className="art-key">
                <span />
                <KeyRound size={14} />
                shift +3
                <span />
              </div>

              <span className="art-label">CIPHERTEXT</span>

              <div className="art-letters encrypted">
                {'KHOOR'.split('').map((letter, i) => (
                  <span key={i}>{letter}</span>
                ))}
              </div>

              <div className="art-success">
                <span className="live-dot" />
                Secret message unlocked.
              </div>
            </div>
          </div>
        </section>

        {/* CHAPTER EXPLORER */}
        <section className="chapter-explorer">
          <div className="chapter-heading">
            <div>
              <p className="eyebrow">EXPLORE THE SYLLABUS</p>

              <h2>
                Your learning journey<span>_</span>
              </h2>

              <p className="chapter-subtitle">
                Eight chapters. One mission: master cryptography.
              </p>
            </div>

            <span className="chapter-total">
              08 CHAPTERS
            </span>
          </div>

          <div className="chapter-grid">
            {chapterCounts.map((chapter) => {
              const Icon = chapter.icon
              const isSelected = selectedChapter === chapter.id

              return (
                <button
                  key={chapter.id}
                  type="button"
                  className={`chapter-card ${isSelected ? 'active' : ''}`}
                  aria-pressed={isSelected}
                  onClick={() =>
                    setSelectedChapter(
                      isSelected ? null : chapter.id
                    )
                  }
                >
                  <div className="chapter-card-top">
                    <span className="chapter-number">
                      {String(chapter.id).padStart(2, '0')}
                    </span>

                    <Icon size={22} />
                  </div>

                  <div className="chapter-card-content">
                    <h3>{chapter.title}</h3>
                    <p>{chapter.description}</p>
                  </div>

                  <div className="chapter-card-bottom">
                    <span>{chapter.count} LABS</span>
                    <ArrowRight size={17} />
                  </div>
                </button>
              )
            })}
          </div>
        </section>

        {/* ALGORITHM CATALOG */}
        <section className="algorithm-explorer">
          <div className="catalog-heading">
            <div>
              <p className="eyebrow">HANDS-ON LEARNING</p>

              <h2>
                {selectedChapter
                  ? `Chapter ${selectedChapter} labs`
                  : 'Interactive Algorithm Labs'}
                <span>_</span>
              </h2>
            </div>

            <label className="catalog-search">
              <Search size={16} />

              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                aria-label="Search course labs"
                placeholder="Find your next cipher..."
              />
            </label>
          </div>

          {selectedChapter !== null && (
            <div className="active-chapter-filter">
              <span>
                Showing Chapter {selectedChapter}
              </span>

              <button
                type="button"
                onClick={() => setSelectedChapter(null)}
              >
                Clear filter <X size={14} />
              </button>
            </div>
          )}

          {status === 'loading' && (
            <p role="status" className="catalog-status">
              Loading the course catalog...
            </p>
          )}

          {status === 'error' && (
            <div className="catalog-status" role="status">
              The live catalog is unavailable. You can still open
              the built-in labs below.

              <button onClick={reload}>
                Retry connection
              </button>

              <details>
                <summary>Connection details</summary>
                {error?.message || 'Could not connect to the catalog service.'}
              </details>
            </div>
          )}

          {status !== 'ready' && (
            <div className="course-grid">
              {fallbackLessons.map((lesson, index) => (
                <AlgorithmCard
                  key={lesson.slug}
                  algorithm={{ ...lesson, available: true }}
                  index={index}
                />
              ))}
            </div>
          )}

          {status === 'ready' && units.length === 0 && (
            <p className="catalog-status">
              No algorithms in the catalog yet.
            </p>
          )}

          {status === 'ready' && units.length > 0 && (
            filteredUnits.length > 0 ? (
              filteredUnits.map((unit) => (
                <div className="catalog-unit" key={unit.key}>
                  <h3>{unit.name}</h3>

                  <div className="course-grid">
                    {unit.algorithms.map((algorithm, index) => (
                      <AlgorithmCard
                        key={algorithm.slug}
                        algorithm={algorithm}
                        index={index}
                      />
                    ))}
                  </div>
                </div>
              ))
            ) : (
              <div className="catalog-status">
                No labs match your current search or chapter filter.
              </div>
            )
          )}
        </section>

        {/* FOOTER SIGN-OFF */}
        <p className="home-signoff">
          <Terminal size={15} />
          Made for curious minds. Built for hands-on learning.
        </p>

      </div>
    </div>
  )
}