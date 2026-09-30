import { useEffect, useState } from 'react'
import './LoadingAnimation.css'

const STAGES = [
  { id: 1, name: "AGENT_ROUTING", title: "Establishing compiler nodes" },
  { id: 2, name: "VECTOR_EMBEDDING", title: "Generating design embeddings" },
  { id: 3, name: "DATABASE_SYNC", title: "Syncing project workspace" },
  { id: 4, name: "DATA_SCANNER", title: "Scanning layout geometry" },
  { id: 5, name: "COFFEE_BREAK", title: "Pre-warming generative channels" },
  { id: 6, name: "THREAD_LINTER", title: "Checking syntax schemas" },
  { id: 7, name: "TEMPLATE_WRITER", title: "Assembling Liquid elements" },
  { id: 8, name: "GLITCH_ENCODER", title: "Optimizing section presets" }
]

const STEPS = [
  "UPLOADING ASSETS...",
  "ANALYZING MOCKUP...",
  "SYNTHESIZING SCHEMA...",
  "COMPILING LIQUID...",
  "OPTIMIZING PRESETS...",
  "VALIDATING STANDARDS..."
]

export default function LoadingAnimation({ onComplete, currentWsStep = 'init' }) {
  const [progress, setProgress] = useState(0)
  const [currentStep, setCurrentStep] = useState(0)
  const [bottomToggle, setBottomToggle] = useState(true)

  const STEP_CONFIG = {
    'init': { target: 10, durationMs: 2500 },
    'image_desc': { target: 28, durationMs: 6000 },
    'tags': { target: 40, durationMs: 3000 },
    'vector_fetch': { target: 52, durationMs: 4000 },
    'code_gen': { target: 82, durationMs: 16000 },
    'packaging': { target: 95, durationMs: 3500 },
    'complete': { target: 100, durationMs: 800 },
    'error': { target: 100, durationMs: 500 },
  };

  // 1. Overall progress bar & complete trigger driven by WebSocket step
  useEffect(() => {
    const config = STEP_CONFIG[currentWsStep] || STEP_CONFIG['init'];
    const intervalMs = 100;
    const targetVal = config.target;
    
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(progressInterval);
          if (onComplete) onComplete();
          return 100;
        }

        if (currentWsStep === 'complete') {
          // Fill up to 100% quickly
          const nextVal = prev + 1.5;
          if (nextVal >= 100) {
            clearInterval(progressInterval);
            if (onComplete) onComplete();
            return 100;
          }
          return nextVal;
        }

        if (prev < targetVal) {
          // Calculate step size to span the distance over durationMs smoothly
          const totalSteps = config.durationMs / intervalMs;
          const stepSize = Math.max(0.05, (targetVal - prev) / (totalSteps * 0.6));
          return Math.min(targetVal, prev + stepSize);
        } else {
          // Asymptotic crawl: continuously creep forward without freezing or reaching 99%
          if (prev < 99) {
            const remaining = 99 - prev;
            return prev + Math.max(0.002, remaining * 0.001);
          }
          return prev;
        }
      });
    }, intervalMs);

    return () => clearInterval(progressInterval);
  }, [currentWsStep, onComplete]);

  // Compute stage based on progress (0 to 100) mapped to 8 stages
  const currentStage = Math.min(
    STAGES.length - 1,
    Math.floor((progress / 100) * STAGES.length)
  );

  // 3. Cycle glitch status steps
  useEffect(() => {
    const stepInterval = setInterval(() => {
      setCurrentStep((prev) => (prev + 1) % STEPS.length)
    }, 4000)

    return () => clearInterval(stepInterval)
  }, [])

  // 4. Toggle bottom generating visualizer (translate between 3D hopper and glitch text)
  useEffect(() => {
    const toggleInterval = setInterval(() => {
      setBottomToggle((prev) => !prev)
    }, 4500)

    return () => clearInterval(toggleInterval)
  }, [])

  // Render animation for each stage slot
  const renderStageAnimation = (index) => {
    switch (index) {
      case 0: // 1. Two-block spinner
        return (
          <div className="spinner-container">
            <div className="two-block-spinner"></div>
          </div>
        )
      case 1: // 2. SVG Polygons
        return (
          <div className="polygon-container">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" className="polygon-svg">
              <g>
                <polygon
                  strokeWidth="1"
                  stroke="#d4502a"
                  fill="none"
                  points="70,70 148,50 130,130 50,150"
                  id="poly-bounce"
                ></polygon>
                <polygon
                  strokeWidth="1"
                  stroke="#d4502a"
                  fill="none"
                  points="70,70 148,50 130,130 50,150"
                  id="poly-bounce2"
                ></polygon>
                <polygon
                  strokeWidth="2"
                  fill="#1e1e1e"
                  points="70,70 150,50 130,130 50,150"
                ></polygon>
                <polygon
                  fill="url(#coralGrad)"
                  points="100,70 150,100 100,130 50,100"
                ></polygon>
                <defs>
                  <linearGradient y2="100%" x2="10%" y1="0%" x1="0%" id="coralGrad">
                    <stop style={{ stopColor: '#0a0a0a', stopOpacity: 1 }} offset="20%"></stop>
                    <stop style={{ stopColor: '#d4502a', stopOpacity: 0.5 }} offset="80%"></stop>
                  </linearGradient>
                </defs>
                <polygon
                  transform="translate(20, 31)"
                  strokeWidth="2"
                  fill="#d4502a"
                  points="80,50 80,75 80,99 40,75"
                ></polygon>
                <polygon
                  transform="translate(20, 31)"
                  strokeWidth="2"
                  fill="url(#coralGrad2)"
                  points="40,-40 80,-40 80,99 40,75"
                ></polygon>
                <defs>
                  <linearGradient y2="100%" x2="0%" y1="-17%" x1="10%" id="coralGrad2">
                    <stop style={{ stopColor: '#d4502a00', stopOpacity: 1 }} offset="20%"></stop>
                    <stop style={{ stopColor: '#d4502a66', stopOpacity: 1 }} offset="100%" id="animatedStop"></stop>
                  </linearGradient>
                </defs>
                <polygon
                  transform="rotate(180 100 100) translate(20, 20)"
                  strokeWidth="2"
                  fill="#f3d9cd"
                  points="80,50 80,75 80,99 40,75"
                ></polygon>
                <polygon
                  transform="rotate(0 100 100) translate(60, 20)"
                  strokeWidth="2"
                  fill="url(#coralGrad3)"
                  points="40,-40 80,-40 80,85 40,110.2"
                ></polygon>
                <defs>
                  <linearGradient y2="100%" x2="10%" y1="0%" x1="0%" id="coralGrad3">
                    <stop style={{ stopColor: '#d4502a00', stopOpacity: 1 }} offset="20%"></stop>
                    <stop style={{ stopColor: '#d4502a66', stopOpacity: 1 }} offset="100%" id="animatedStop"></stop>
                  </linearGradient>
                </defs>
                <polygon
                  transform="rotate(45 100 100) translate(80, 95)"
                  strokeWidth="2"
                  fill="#f3d9cd"
                  points="5,0 5,5 0,5 0,0"
                  id="poly-particles"
                ></polygon>
                <polygon
                  transform="rotate(45 100 100) translate(80, 55)"
                  strokeWidth="2"
                  fill="#d4502a"
                  points="6,0 6,6 0,6 0,0"
                  id="poly-particles"
                ></polygon>
                <polygon
                  strokeWidth="2"
                  fill="#161616"
                  points="29.5,99.8 100,142 100,172 29.5,130"
                ></polygon>
              </g>
            </svg>
          </div>
        )
      case 2: // 3. Pulse dots
        return (
          <div className="dots-pulse-container">
            <div className="pulse-dot"></div>
            <div className="pulse-dot"></div>
            <div className="pulse-dot"></div>
            <div className="pulse-dot"></div>
            <div className="pulse-dot"></div>
          </div>
        )
      case 3: // 4. Isometric 3D Box Hopper
        return (
          <div className="iso-loader stack-iso" aria-hidden="true">
            <div className="box box0"><div></div></div>
            <div className="box box1"><div></div></div>
            <div className="box box2"><div></div></div>
            <div className="box box3"><div></div></div>
            <div className="box box4"><div></div></div>
            <div className="box box5"><div></div></div>
            <div className="box box6"><div></div></div>
            <div className="box box7"><div></div></div>
            <div className="ground"><div></div></div>
          </div>
        )
      case 4: // 7. Coffee cup
        return (
          <div className="coffee-cup-loader">
            <div className="cup">
              <div className="cup-handle"></div>
              <div className="smoke one"></div>
              <div className="smoke two"></div>
              <div className="smoke three"></div>
            </div>
            <div className="load">..........</div>
          </div>
        )
      case 5: // 8. Gearbox
        return (
          <div className="gear-visualizer">
            <div className="gearbox">
              <div className="gear-overlay"></div>
              <div className="gear-item one">
                <div className="gear-inner">
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                </div>
              </div>
              <div className="gear-item two">
                <div className="gear-inner">
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                </div>
              </div>
              <div className="gear-item three">
                <div className="gear-inner">
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                </div>
              </div>
              <div className="gear-item four large">
                <div className="gear-inner">
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                  <div className="bar"></div>
                </div>
              </div>
            </div>
          </div>
        )
      case 6: // 9. Typewriter
        return (
          <div className="typewriter-container">
            <div className="typewriter">
              <div className="slide"><i></i></div>
              <div className="paper"></div>
              <div className="keyboard"></div>
            </div>
          </div>
        )
      case 7: // 10. Glitch character encoder
        return (
          <div className="glitch-mini-container">
            <div className="glitch-wrapper">
              <span className="glitch-letter">L</span>
              <span className="glitch-letter">I</span>
              <span className="glitch-letter">Q</span>
              <span className="glitch-letter">U</span>
              <span className="glitch-letter">I</span>
              <span className="glitch-letter">D</span>
            </div>
          </div>
        )
      default:
        return null
    }
  }

  return (
    <div className="loading-overlay">
      {/* Background ambient orb */}
      <div className="loading-ambient-glow" />

      {/* Futuristic laser scan lines */}
      <div className="scanline-container" />

      {/* HEADER SECTION */}
      <div className="loading-header">
        <span className="live-badge">● COMPILER TIMELINE RUNNING</span>
        <h2>Shopify Section Generator v2.0</h2>
      </div>

      {/* PROGRESS BAR */}
      <div className="compiler-progress-container">
        <div className="progress-bar-label">
          <span>PROGRESS</span>
          <span>{Math.round(progress)}%</span>
        </div>
        <div className="progress-bar-track">
          <div className="progress-bar-fill" style={{ width: `${progress}%` }}></div>
        </div>
      </div>

      {/* STACKED SUB-ANIMATIONS (Carousel Slider) */}
      <div className="stack-visualizer-container">
        <div className="stack-slider-track" style={{ transform: `translateX(-${currentStage * 100}%)` }}>
          {STAGES.map((stage, idx) => (
            <div className="stack-slider-slide" key={stage.id}>
              <div className="stage-title">STAGE {stage.id}/8 — {stage.name}</div>
              <div className="stage-subtitle">{stage.title}</div>
              <div className="stage-animation-box">
                {renderStageAnimation(idx)}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* FIXED BOTTOM SECTION (Translating generating animation & glitch status text) */}
      <div className="fixed-bottom-bar">
        <div className="bottom-visualizer-title">ACTIVE COMPILING ROUTINES</div>
        <div className="bottom-slider-container">
          <div className="bottom-slider-track" style={{ transform: `translateX(${bottomToggle ? '0%' : '-100%'})` }}>
            <div className="bottom-slide">
              {/* Scanning GENERATING text loader */}
              <div className="scan-text-container">
                <p className="scan-loader-text"><span>GENERATING...</span></p>
              </div>
            </div>
            <div className="bottom-slide">
              {/* Glitch status text step */}
              <div className="loader-wrapper mini-loader" key={currentStep}>
                {STEPS[currentStep].split('').map((char, index) => (
                  <span 
                    key={`${char}-${index}`} 
                    className="loader-letter" 
                    style={{ animationDelay: `${index * 0.05}s` }}
                  >
                    {char === ' ' ? '\u00A0' : char}
                  </span>
                ))}
                <div className="loader"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
