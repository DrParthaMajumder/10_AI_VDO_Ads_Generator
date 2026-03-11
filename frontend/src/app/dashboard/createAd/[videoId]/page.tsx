"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import axios from "axios";
import VideoScript from "./_components/VideoScript";
import AvaterList from "./_components/AvaterList";
import VoiceList from "./_components/VoiceList";
import BackgroundImageUploader from "./_components/BackgroundImageUploader";

export default function VideoPage() {
  const [backgroundImageUrl, setBackgroundImageUrl] = useState<string | null>(null);
  const params = useParams();
  const videoId = params.videoId;

  const [videoDetails, setVideoDetails] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (!videoId) return;
    setLoading(true);
    axios
      .get("http://localhost:8000/get-video-script", { params: { id: videoId } })
      .then((res) => {
        let data = res.data;
        if (Array.isArray(data.script) && data.script.length > 0 && !data.selectedScript) {
          data = { ...data, selectedScript: data.script[0].content };
        }
        setVideoDetails(data);
        setError(null);
      })
      .catch((err) => {
        setError(err.response?.data?.detail || err.message);
        setVideoDetails(null);
      })
      .finally(() => setLoading(false));
  }, [videoId]);

  const onHandleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    const { name, value } = e.target;
    setVideoDetails((prev: any) => ({ ...prev, [name]: value }));
  };

  const handleBackgroundImageChange = (url: string | null, file?: File) => {
    setBackgroundImageUrl(url);
    setVideoDetails((prev: any) => ({ ...prev, backgroundImageUrl: url }));
  };

  const scriptItems = videoDetails?.script || [];

  useEffect(() => {
    console.log("videoDetails:", videoDetails);
  }, [videoDetails]);
  

  const handleGenerate = async () => {
    if (!videoDetails) return;

    const requestBody = {
      videodata_id: videoId,
      script: videoDetails.selectedScript,
      avatar_id: videoDetails.avatar_id,
      voice_id: videoDetails.voice_id,
      background_image_url: videoDetails.backgroundImageUrl || backgroundImageUrl,
    };

    try {
      setLoading(true);
      setError(null);
      const response = await axios.post(
        "http://127.0.0.1:8000/generate-avatar-video-inngest",
        requestBody,
        { headers: { "Content-Type": "application/json" } }
      );
      // handle response as needed (e.g., set job ID, etc.)
      console.log("Generation started:", response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || "Unknown error");
    } finally {
      setLoading(false);
    }
  };
  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-slate-100 to-slate-200 py-16 font-sans">
      <div className="max-w-6xl mx-auto bg-white rounded-3xl shadow-2xl px-12 py-14 border border-slate-100 flex flex-col gap-8">
        <h1 className="text-5xl font-extrabold mb-1 tracking-tight text-slate-800 drop-shadow-sm">
          Create Video Ad
        </h1>

        <hr className="border-t-2 border-slate-100 mb-7" />

        <div className="mb-8">
          <label className="font-semibold mb-2 text-lg text-indigo-600 block tracking-wide">
            Video Project Topic
          </label>
          <input
            value={videoDetails?.topic || ""}
            readOnly
            className="w-full py-4 px-5 rounded-2xl border border-slate-200 text-xl bg-slate-50 text-slate-800 font-semibold outline-none shadow-sm transition focus:border-indigo-400 focus:shadow-md"
          />
        </div>

        {videoDetails && (
          <VideoScript
            videoDetails={videoDetails}
            onHandleInputChange={onHandleInputChange}
          />
        )}

        <AvaterList videoDetails={videoDetails} onHandleInputChange={onHandleInputChange} />

        {loading && (
          <div className="text-gray-400 mt-8 text-center">Loading video details...</div>
        )}
        {error && (
          <div className="text-rose-600 mt-8 text-center font-semibold">Error: {error}</div>
        )}

        <VoiceList videoDetails={videoDetails} onHandleInputChange={onHandleInputChange} />

        <BackgroundImageUploader
          imageUrl={videoDetails?.backgroundImageUrl || backgroundImageUrl}
          onImageChange={handleBackgroundImageChange}
        />

        <button
          className="px-6 py-3 mt-6 rounded-xl bg-indigo-600 text-white font-bold text-lg shadow hover:bg-indigo-700 transition disabled:opacity-50"
          onClick={handleGenerate}
          disabled={loading}
        >
          {loading ? "Generating..." : "Generate"}
        </button>
      </div>
    </div>
  );
}
