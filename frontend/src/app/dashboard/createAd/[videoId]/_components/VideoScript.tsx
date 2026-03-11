import React from "react";

interface ScriptItem {
  id: number;
  content: string;
}

interface VideoScriptProps {
  videoDetails: any;
  onHandleInputChange: (
    e: React.ChangeEvent<
      HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement
    >
  ) => void;
}

const VideoScript: React.FC<VideoScriptProps> = ({
  videoDetails,
  onHandleInputChange,
}) => {
  const scriptItems = videoDetails?.script || [];

  const handleScriptClick = (item: ScriptItem) => {
    const syntheticEvent = {
      target: { name: "selectedScript", value: item.content },
    } as React.ChangeEvent<HTMLTextAreaElement>;
    onHandleInputChange(syntheticEvent);
  };

  return (
    <>
      <div className="mb-8">
        <label className="font-semibold mb-2 text-lg text-indigo-600 block tracking-wide">
          Video Script
        </label>
        <textarea
          name="selectedScript"
          value={videoDetails.selectedScript}

          onChange={onHandleInputChange}
          className="w-full min-h-[120px] py-4 px-5 rounded-2xl border border-slate-200 text-base bg-slate-50 text-slate-800 font-semibold resize-vertical outline-none shadow-sm transition focus:border-indigo-400 focus:shadow-md text-justify"
        />
      </div>
      <div className="flex gap-7 overflow-x-auto mt-2 pb-2">
        {Array.isArray(scriptItems) && scriptItems.length > 0 ? (
          scriptItems.map((item, idx) => (
            <div
              key={idx}
              onClick={() => handleScriptClick(item)}
              className={`min-w-[370px] max-w-[370px] min-h-[90px] max-h-[132px]
                rounded-2xl px-6 py-5 shadow-md font-medium text-base leading-snug cursor-pointer
                border transition-all duration-200 select-none relative group
                ${videoDetails.selectedScript === item.content
                  ? "bg-gradient-to-br from-indigo-600 to-indigo-400 text-white border-indigo-700 shadow-xl scale-105"
                  : "bg-white text-slate-900 border-slate-200 hover:border-indigo-400 hover:shadow-lg hover:scale-105"
                } line-clamp-3`}
              title={item.content}
            >
              {videoDetails.selectedScript === item.content && (
                <span className="absolute left-0 top-0 h-full w-1.5 bg-indigo-400 rounded-l-2xl" />
              )}
              <div className="relative z-10 text-justify">
                {item.content}
              </div>
            </div>
          ))
        ) : (
          <div className="text-slate-400">No script items found.</div>
        )}
      </div>
    </>
  );
};

export default VideoScript;
