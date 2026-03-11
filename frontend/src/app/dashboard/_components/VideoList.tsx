import { VideoOff } from "lucide-react";

const VideoList = () => {
  // No videos available yet
  return (
    <div className="flex flex-col items-center justify-center h-60 text-center text-gray-400 border border-dashed border-gray-200 rounded-lg p-8 bg-gray-50">
      <VideoOff className="w-12 h-12 mb-2" />
      <p className="text-lg font-semibold mb-1">No Videos Yet</p>
      <p className="text-sm">Once you generate videos, they will appear here.</p>
    </div>
  );
};

export default VideoList;
