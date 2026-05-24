import { useRef, useState } from "react";
import "./App.css";

function App() {
  const mediaRecorderRef = useRef(null);

  const chunksRef = useRef([]);

  const [recording, setRecording] = useState(false);
  const [reply, setReply] = useState("");
  const [sentiment, setSentiment] = useState("");

  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: true,
    });

    const mediaRecorder = new MediaRecorder(stream);

    mediaRecorderRef.current = mediaRecorder;

    chunksRef.current = [];

    // collect audio chunks

    mediaRecorder.ondataavailable = (event) => {
      chunksRef.current.push(event.data);
    };

    // when recording stops

    mediaRecorder.onstop = async () => {
      // create audio blob

      const audioBlob = new Blob(chunksRef.current, {
        type: "audio/wav",
      });

      // create form data

      const formData = new FormData();

      formData.append("audio", audioBlob, "voice.wav");

      // send to backend

      const response = await fetch("http://127.0.0.1:8000/voice-chat", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      setReply(data?.reply);
      setSentiment(data?.sentiment);

      const speech = new SpeechSynthesisUtterance(data.reply);

      speechSynthesis.speak(speech);
    };

    mediaRecorder.start();

    setRecording(true);
  };

  const stopRecording = () => {
    mediaRecorderRef.current.stop();

    setRecording(false);
  };

  return (
    <div className='App-header'>
      <h1>Talk To Me</h1>

      <div className='container'>
        {!recording ? (
          <button className='voice-btn start-btn' onClick={startRecording}>
            🎤
          </button>
        ) : (
          <button className='voice-btn stop-btn' onClick={stopRecording}>
            ⏹
          </button>
        )}

        <div className='response-box'>
          {reply || "AI response appears here..."}

          {reply && <h5>Sentiment: {sentiment||"NA"}</h5>}
        </div>
      </div>
    </div>
  );
}

export default App;
