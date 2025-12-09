/**
 * Wake word activated voice assistant (Jarvis/TARS/Bujji style)
 * Continuously listens and activates when wake word is detected
 */
import { useState, useEffect, useRef } from 'react';

const WAKE_WORDS = ['jarvis', 'tars', 'bujji', 'friday', 'computer'];

export default function WakeWordVoice({ onCommand, disabled }) {
  const [isListening, setIsListening] = useState(false);
  const [isActivated, setIsActivated] = useState(false);
  const [lastHeard, setLastHeard] = useState('');
  const [wakeWord, setWakeWord] = useState('jarvis');
  const [showSettings, setShowSettings] = useState(false);
  const recognitionRef = useRef(null);
  const isSupported = useRef(false);
  const commandTimeoutRef = useRef(null);

  useEffect(() => {
    // Check browser support
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      isSupported.current = true;
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      
      recognitionRef.current.continuous = true; // Keep listening
      recognitionRef.current.interimResults = true; // Get partial results
      recognitionRef.current.lang = 'en-US';
      recognitionRef.current.maxAlternatives = 1;

      recognitionRef.current.onresult = (event) => {
        const results = event.results;
        const lastResult = results[results.length - 1];
        const transcript = lastResult[0].transcript.toLowerCase().trim();
        
        setLastHeard(transcript);

        // Check if wake word is in the transcript
        if (!isActivated && WAKE_WORDS.some(word => transcript.includes(word))) {
          const detectedWakeWord = WAKE_WORDS.find(word => transcript.includes(word));
          
          // Only activate if it matches the selected wake word
          if (detectedWakeWord === wakeWord.toLowerCase()) {
            setIsActivated(true);
            playActivationSound();
            
            // Extract command after wake word
            const commandStart = transcript.indexOf(wakeWord.toLowerCase()) + wakeWord.length;
            const command = transcript.substring(commandStart).trim();
            
            // Clear any existing timeout
            if (commandTimeoutRef.current) {
              clearTimeout(commandTimeoutRef.current);
            }
            
            // Wait for final result
            if (lastResult.isFinal && command) {
              onCommand(command);
              setIsActivated(false);
            } else {
              // Set timeout to capture command
              commandTimeoutRef.current = setTimeout(() => {
                if (command) {
                  onCommand(command);
                }
                setIsActivated(false);
              }, 2000);
            }
          }
        } else if (isActivated && lastResult.isFinal) {
          // Already activated, capture the command
          onCommand(transcript);
          setIsActivated(false);
        }
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        if (event.error === 'no-speech' || event.error === 'audio-capture') {
          // Auto-restart on common errors
          if (isListening) {
            setTimeout(() => {
              try {
                recognitionRef.current?.start();
              } catch (e) {
                // Ignore if already started
              }
            }, 1000);
          }
        }
      };

      recognitionRef.current.onend = () => {
        // Auto-restart if still listening
        if (isListening) {
          try {
            recognitionRef.current?.start();
          } catch (e) {
            // Ignore if already started
          }
        }
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      if (commandTimeoutRef.current) {
        clearTimeout(commandTimeoutRef.current);
      }
    };
  }, [isListening, isActivated, wakeWord, onCommand]);

  const playActivationSound = () => {
    // Simple beep sound using Web Audio API
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.1);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.1);
  };

  const toggleListening = () => {
    if (!recognitionRef.current) return;

    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
      setIsActivated(false);
    } else {
      try {
        recognitionRef.current.start();
        setIsListening(true);
      } catch (e) {
        console.error('Failed to start recognition:', e);
      }
    }
  };

  if (!isSupported.current) {
    return null;
  }

  return (
    <div className="relative">
      {/* Wake Word Settings */}
      {showSettings && (
        <div className="absolute bottom-full mb-2 right-0 bg-white rounded-lg shadow-xl p-4 w-64 border border-gray-200 z-50">
          <h3 className="font-semibold text-gray-800 mb-3">Wake Word Settings</h3>
          <div className="space-y-2">
            {['Jarvis', 'TARS', 'Bujji', 'Friday', 'Computer'].map((word) => (
              <button
                key={word}
                onClick={() => {
                  setWakeWord(word.toLowerCase());
                  setShowSettings(false);
                }}
                className={`w-full text-left px-3 py-2 rounded-lg transition-colors ${
                  wakeWord === word.toLowerCase()
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                }`}
              >
                {word}
              </button>
            ))}
          </div>
          <button
            onClick={() => setShowSettings(false)}
            className="mt-3 w-full text-sm text-gray-500 hover:text-gray-700"
          >
            Close
          </button>
        </div>
      )}

      {/* Main Button */}
      <div className="flex flex-col gap-2">
        <button
          type="button"
          onClick={toggleListening}
          disabled={disabled}
          className={`relative p-4 rounded-xl transition-all duration-300 ${
            isActivated
              ? 'bg-gradient-to-r from-green-500 to-emerald-600 text-white shadow-lg shadow-green-500/50 scale-110'
              : isListening
              ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg shadow-blue-500/50'
              : 'bg-gradient-to-r from-gray-400 to-gray-500 hover:from-gray-500 hover:to-gray-600 text-white shadow-md'
          } ${disabled ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105'}`}
          title={isListening ? `Say "${wakeWord}" to activate` : 'Start wake word listening'}
        >
          <div className="relative">
            {isActivated ? (
              // Activated - listening for command
              <svg className="w-6 h-6 animate-pulse" fill="currentColor" viewBox="0 0 20 20">
                <path d="M2 5a2 2 0 012-2h7a2 2 0 012 2v4a2 2 0 01-2 2H9l-3 3v-3H4a2 2 0 01-2-2V5z" />
                <path d="M15 7v2a4 4 0 01-4 4H9.828l-1.766 1.767c.28.149.599.233.938.233h2l3 3v-3h2a2 2 0 002-2V9a2 2 0 00-2-2h-1z" />
              </svg>
            ) : isListening ? (
              // Listening for wake word
              <svg className="w-6 h-6 animate-pulse" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M7 4a3 3 0 016 0v4a3 3 0 11-6 0V4zm4 10.93A7.001 7.001 0 0017 8a1 1 0 10-2 0A5 5 0 015 8a1 1 0 00-2 0 7.001 7.001 0 006 6.93V17H6a1 1 0 100 2h8a1 1 0 100-2h-3v-2.07z" clipRule="evenodd" />
              </svg>
            ) : (
              // Not listening
              <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M7 4a3 3 0 016 0v4a3 3 0 11-6 0V4zm4 10.93A7.001 7.001 0 0017 8a1 1 0 10-2 0A5 5 0 015 8a1 1 0 00-2 0 7.001 7.001 0 006 6.93V17H6a1 1 0 100 2h8a1 1 0 100-2h-3v-2.07z" clipRule="evenodd" />
              </svg>
            )}
            
            {/* Ripple effect when activated */}
            {isActivated && (
              <span className="absolute inset-0 animate-ping rounded-xl bg-green-400 opacity-75" />
            )}
          </div>
        </button>

        {/* Settings Button */}
        <button
          type="button"
          onClick={() => setShowSettings(!showSettings)}
          className="p-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-700 transition-colors"
          title="Wake word settings"
        >
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z" clipRule="evenodd" />
          </svg>
        </button>
      </div>

      {/* Status Text */}
      {isListening && (
        <div className="mt-2 text-xs text-center">
          {isActivated ? (
            <span className="text-green-600 font-semibold animate-pulse">
              🎤 Listening for command...
            </span>
          ) : (
            <span className="text-blue-600">
              Say "<span className="font-semibold capitalize">{wakeWord}</span>" to activate
            </span>
          )}
          {lastHeard && !isActivated && (
            <div className="text-gray-400 mt-1 truncate max-w-xs">
              Heard: {lastHeard}
            </div>
          )}
        </div>
      )}
    </div>
  );
}