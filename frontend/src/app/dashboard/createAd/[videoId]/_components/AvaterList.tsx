import React, { useEffect, useState } from "react";
import axios from "axios";

type Avatar = {
  id: string;
  name: string;
  preview: string;
};

type AvaterListProps = {
  videoDetails: any;
  onHandleInputChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
};

const AvaterList: React.FC<AvaterListProps> = ({ videoDetails, onHandleInputChange }) => {
  const [avatars, setAvatars] = useState<Avatar[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;
    axios
      .get("http://localhost:8000/avatars")
      .then((res) => {
        if (isMounted) setAvatars(res.data);
      })
      .catch((err) => {
        if (isMounted) setError("Failed to load avatars");
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });
    return () => {
      isMounted = false;
    };
  }, []);

  const selectedAvatarId = videoDetails?.avatar_id;

  if (loading) return <div>Loading avatars...</div>;
  if (error) return <div>{error}</div>;

  return (
    <div
      className="grid grid-cols-[repeat(auto-fit,minmax(160px,1fr))] gap-8 p-6 bg-[#fafbfc] rounded-2xl shadow-lg h-[400px] overflow-y-auto"
    >
      {avatars.slice(0, 50).map((avatar) => (
        <button
          type="button"
          key={avatar.id}
          className={`bg-white rounded-2xl shadow-md p-5 flex flex-col items-center transition-transform duration-200 cursor-pointer border min-h-[200px] min-w-[140px] max-w-[200px] mx-auto box-border focus:outline-none hover:scale-[1.03] hover:-translate-y-1 hover:shadow-2xl ${selectedAvatarId === avatar.id ? 'border-indigo-500 ring-2 ring-indigo-300' : 'border-[#ececec]'}`}
          onClick={() => {
            if (selectedAvatarId === avatar.id) {
              // Deselect if already selected
              const fakeEvent = {
                target: { name: "avatar_id", value: "" }
              } as unknown as React.ChangeEvent<HTMLInputElement>;
              onHandleInputChange(fakeEvent);
            } else {
              const fakeEvent = {
                target: { name: "avatar_id", value: avatar.id }
              } as unknown as React.ChangeEvent<HTMLInputElement>;
              onHandleInputChange(fakeEvent);
            }
          }}
          aria-pressed={selectedAvatarId === avatar.id}
        >
          <div className="flex items-center gap-2 mb-3 w-full justify-center">
            <img
              src={avatar.preview}
              alt={avatar.name}
              className="w-24 h-24 rounded-full object-cover border-4 border-[#f1f1f1] bg-[#f8f9fa] shadow-sm transition-shadow duration-150"
            />
            {selectedAvatarId === avatar.id && (
              <input
                type="checkbox"
                checked={true}
                readOnly
                className="accent-indigo-500 w-5 h-5 ml-2"
                tabIndex={-1}
              />
            )}
          </div>
          <div
            className="font-medium text-lg text-[#222] mt-1 tracking-wide text-center whitespace-pre-line text-shadow"
          >
            {avatar.name}
          </div>
        </button>
      ))}
    </div>
  );
};

export default AvaterList;