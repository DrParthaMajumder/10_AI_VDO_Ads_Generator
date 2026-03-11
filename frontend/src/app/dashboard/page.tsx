"use client";
import DashboardSidebar from "./_components/DashboardSidebar";
import HeroSection from "./_components/HeroSection";
import CreateAd from "./_components/CreateAd";
import VideoList from "./_components/VideoList";

import { useUser } from "@clerk/nextjs";
import { useEffect } from "react";
import axios from "axios";

export default function DashboardPage() {
  const { user, isSignedIn } = useUser();

  useEffect(() => {
    if (isSignedIn && user) {
      const currentUser = user;
      async function saveUserToSupabase() {
        const payload = {
          clerk_id: currentUser.id,
          email: currentUser.primaryEmailAddress?.emailAddress || "",
          first_name: currentUser.firstName || "",
          last_name: currentUser.lastName || "",
          image_url: currentUser.imageUrl || "",
        };
        try {
          await axios.post("http://127.0.0.1:8000/users", payload);
        } catch (error) {
          // Optionally handle error
        }
      }

      saveUserToSupabase();
    }
  }, [isSignedIn, user]);

  return (
    <div className="min-h-screen flex bg-[#f5f6fa] dark:bg-gradient-to-br dark:from-[#23262F] dark:via-[#23262F] dark:to-[#181a20]">
      <main className="flex-1 p-8 overflow-y-auto">
        <HeroSection />
        <div className="flex flex-col gap-8 mt-8">
          <CreateAd />
          <VideoList />
        </div>
      </main>
    </div>
  );
}
