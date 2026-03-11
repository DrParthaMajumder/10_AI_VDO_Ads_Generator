"use client";
import { SignedIn, SignedOut, UserButton, SignInButton, SignUpButton } from "@clerk/nextjs";

export default function Header() {
  return (
    <header className="w-full bg-[#181a20] shadow-lg fixed top-0 left-0 z-40 h-16 flex items-center px-8 md:px-16">
      <div className="flex items-center justify-between w-full">
        <a href="/" className="flex items-center gap-3">
          <img src="/logo.svg" alt="Logo" className="h-9 w-9" />
          <span className="text-white text-xl font-bold tracking-tight">VisionSpot</span>
        </a>
        <nav className="hidden md:flex items-center gap-10 text-white font-semibold text-base ml-10">
          <a href="#features" className="hover:text-[#b093fa] transition">Features</a>
          <a href="#pricing" className="hover:text-[#b093fa] transition">Pricing</a>
          <a href="#examples" className="hover:text-[#b093fa] transition">Examples</a>
        </nav>
        <div className="flex items-center gap-4 ml-6">
          <SignedOut>
            <SignInButton mode="redirect" forceRedirectUrl="/dashboard">
              <button className="px-4 py-2 rounded-lg bg-[#b093fa] hover:bg-[#a07be9] text-white font-bold text-base shadow transition">Sign In</button>
            </SignInButton>
            <SignUpButton mode="redirect" forceRedirectUrl="/dashboard">
              <button className="px-4 py-2 rounded-lg border border-[#b093fa] text-[#b093fa] hover:bg-[#b093fa] hover:text-white font-bold text-base transition">Sign Up</button>
            </SignUpButton>
          </SignedOut>
          <SignedIn>
            <UserButton/>
          </SignedIn>
        </div>
      </div>
    </header>
  );
}
