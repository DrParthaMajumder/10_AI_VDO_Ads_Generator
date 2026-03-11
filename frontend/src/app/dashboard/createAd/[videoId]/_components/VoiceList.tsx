import React, { useEffect, useState } from "react";
import axios from "axios";

interface Voice {
  voice_id: string;
  name: string;
  language: string;
  gender: string;
  preview_audio?: string;
}

type VoiceListProps = {
  videoDetails: any;
  onHandleInputChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
};

const VoiceList: React.FC<VoiceListProps> = ({ videoDetails, onHandleInputChange }) => {
  const [voices, setVoices] = useState<Voice[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchVoices = async () => {
      try {
        setLoading(true);
        setError(null);
        const res = await axios.get("http://localhost:8000/voices");
        setVoices(res.data.voices || []);
      } catch (err: any) {
        setError(err.message || "Unknown error");
      } finally {
        setLoading(false);
      }
    };

    fetchVoices();
  }, []);

  const selectedVoiceId = videoDetails?.voice_id;

  const handleVoiceClick = (voiceId: string) => {
    if (selectedVoiceId === voiceId) {
      // Deselect if already selected
      const fakeEvent = {
        target: { name: "voice_id", value: "" }
      } as unknown as React.ChangeEvent<HTMLInputElement>;
      onHandleInputChange(fakeEvent);
    } else {
      const fakeEvent = {
        target: { name: "voice_id", value: voiceId }
      } as unknown as React.ChangeEvent<HTMLInputElement>;
      onHandleInputChange(fakeEvent);
    }
  };

  if (loading) return <div className="text-center py-8">Loading voices...</div>;
  if (error) return <div className="text-red-500 py-8 text-center">{error}</div>;

  return (
    <div className="max-h-[400px] overflow-y-auto rounded-2xl bg-[#fafbfc] p-2">
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6 p-4">
        {voices.slice(0, 50).map((voice) => {
          const isSelected = selectedVoiceId === voice.voice_id;
          return (
            <button
              type="button"
              key={voice.voice_id}
              className={`bg-white rounded-lg shadow-md p-6 flex flex-col items-center transition-shadow border min-h-[140px] w-full hover:shadow-xl focus:outline-none cursor-pointer ${isSelected ? 'border-indigo-500 ring-2 ring-indigo-300' : 'border-gray-100'}`}
              onClick={() => handleVoiceClick(voice.voice_id)}
              aria-pressed={isSelected}
            >
              <div className="flex items-center gap-2 mb-1 w-full justify-center">
                <span className="font-bold text-lg">{voice.name}</span>
                {isSelected && (
                  <input
                    type="checkbox"
                    checked={isSelected}
                    readOnly
                    className="accent-indigo-500 w-5 h-5 ml-2"
                    tabIndex={-1}
                  />
                )}
              </div>
              <div className="text-gray-600 text-sm mb-2">
                {voice.language} &middot; {voice.gender}
              </div>
              {voice.preview_audio ? (
                <audio controls src={voice.preview_audio} className="w-full mt-2">
                  Your browser does not support the audio element.
                </audio>
              ) : (
                <div className="text-xs text-gray-400 mt-2">No preview available</div>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
};

export default VoiceList;
