"use client";
import axios from "axios";
import { useState, useEffect } from "react";
import { Video } from "lucide-react";
import { useUser } from "@clerk/nextjs";
import { v4 as uuidv4 } from "uuid";
import { useRouter } from "next/navigation";

async function fetchUserByEmail(email: string) {
  try {
    const res = await axios.get(`http://127.0.0.1:8000/users/email/${encodeURIComponent(email)}`);
    return res.data;
  } catch (error: any) {
    throw new Error(error.response?.data?.detail || "User not found");
  }
}

async function createUserInBackend(payload: {
  clerk_id: string;
  email: string;
  first_name?: string | null;
  last_name?: string | null;
  image_url?: string | null;
}) {
  const res = await axios.post("http://127.0.0.1:8000/users/", payload, {
    headers: { "Content-Type": "application/json" },
  });
  return res.data;
}

import { useUserStore } from "@/app/store/userStore";

export default function CreateAdPage() {
  const { user } = useUser();
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const users = useUserStore(state => state.users);
  const setUsers = useUserStore(state => state.setUsers);

  useEffect(() => {
    const email = user?.primaryEmailAddress?.emailAddress;
    if (!email || !user?.id) return;

    fetchUserByEmail(email)
      .then((backendUser) => {
        const exists = users.some((u) => u.id === backendUser.id);
        if (!exists) setUsers([...users, backendUser]);
      })
      .catch(async (err) => {
        const detail = err?.message || "";
        if (detail.toLowerCase().includes("not found")) {
          try {
            const created = await createUserInBackend({
              clerk_id: user.id,
              email,
              first_name: user.firstName,
              last_name: user.lastName,
              image_url: user.imageUrl,
            });
            const exists = users.some((u) => u.id === created.id);
            if (!exists) setUsers([...users, created]);
          } catch (createErr) {
            console.error("Error creating backend user:", createErr);
          }
        } else {
          console.error("Error fetching backend user:", err);
        }
      });
  }, [user, users, setUsers]);

  useEffect(() => {
    console.log("Users in Zustand store:", users);
  }, [users]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      // 1. Generate scripts
      const response = await axios.post("http://127.0.0.1:8000/generate-scripts", { topic });
      const scripts = response.data.scripts;
      console.log("Generated scripts:", scripts);
      const videoId = uuidv4();

      // 2. Save to DB
      if (user && scripts) {
        // Find backend user from Zustand store by email
        const backendUser = users.find(u => u.email === user.primaryEmailAddress?.emailAddress);
        const userIdToSend = backendUser?.id;
        if (!userIdToSend) {
          console.error("No backend user found for this email!");
          setLoading(false);
          return;
        }
        // Ensure scripts is an array of { content: string }
        const formattedScripts = Array.isArray(scripts)
          ? scripts.map((item: any) => ({
            id: item.id,
            content: item.content ?? String(item)
          }))
          : [];
        const payload = {
          id: videoId,
          user_id: userIdToSend,
          topic,
          script: formattedScripts,
        }; console.log("Payload:", payload);

        const saveResponse = await axios.post("http://127.0.0.1:8000/save-video-script", payload);
        console.log("Returned video script ID:", saveResponse.data);
        router.push(`/dashboard/createAd/${saveResponse.data.id}`);
      }
    } catch (error) {
      if (axios.isAxiosError(error) && error.response) {
        console.error("Backend error response:", error.response.data);
      } else {
        console.error("Error calling backend:", error);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-white dark:bg-[#23262F] p-8">
      <div className="flex flex-col items-center w-full max-w-xl">
        {/* Illustration/Icon */}
        <div className="mb-6">
          <Video className="w-20 h-20 text-indigo-500" />
        </div>
        {/* Heading */}
        <h1 className="text-3xl font-bold mb-2 text-gray-900 dark:text-white text-center">
          <span role="img" aria-label="video camera">🎥</span> Create AI Video Ads in Just One Click!
        </h1>
        {/* Subheading */}
        <p className="text-gray-600 dark:text-gray-300 mb-6 text-center text-lg">
          <span role="img" aria-label="rocket">🚀</span> Turn your ideas into stunning, scroll-stopping videos — instantly, effortlessly, and without editing skills!
        </p>
        {/* Input and Button */}
        <form className="w-full flex flex-col items-center" onSubmit={handleSubmit}>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Enter the topic or product info"
            className="w-full rounded-lg border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 px-5 py-3 mb-4 text-base outline-none transition"
          />
          <button
            type="submit"
            className={`w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-lg py-3 text-lg mb-2 transform transition-transform duration-200 hover:scale-105 active:scale-95 flex items-center justify-center ${loading || topic.trim() === "" ? "opacity-70 cursor-not-allowed" : ""}`}
            disabled={loading || topic.trim() === ""}
          >
            {loading ? (
              <>
                <svg
                  className="animate-spin h-5 w-5 mr-2 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
                  />
                </svg>
                Generating...
              </>
            ) : (
              "Generate"
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
