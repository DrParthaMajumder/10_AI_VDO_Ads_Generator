export default function HeroSection() {
  return (
    <section className="relative w-full flex justify-center items-center min-h-[480px] pb-8">
      <img
        src="/homepage_banner.jpg"
        alt="Homepage Banner"
        className="absolute inset-0 w-full h-full object-cover object-center z-0 scale-105 brightness-110"
      />
      <div className="absolute inset-0 bg-gradient-to-br from-[#23262F]/40 via-[#23262F]/50 to-black/60 z-10" />
      <div className="relative z-20 w-full max-w-3xl mx-auto flex flex-col items-center justify-center px-6 py-16 rounded-2xl backdrop-blur-md bg-white/10 shadow-2xl mt-8 animate-fadeIn">
        <h1 className="text-5xl md:text-6xl font-extrabold text-white text-center mb-4 drop-shadow-lg leading-tight">
          Create winning ads with
          <br />
          <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent inline-block animate-gradient">
            AI Actors
          </span>
        </h1>
        <p className="text-xl md:text-2xl text-gray-200 text-center mb-8 max-w-2xl font-medium">
          Generate 100s of winning video ads from text in seconds. No video editing required.
        </p>
        <a href="/dashboard" className="px-10 py-4 bg-gradient-to-r from-indigo-500 to-pink-500 hover:from-indigo-600 hover:to-pink-600 focus:ring-2 focus:ring-indigo-300 text-white rounded-xl shadow-xl text-xl font-semibold transition-all duration-200 mb-2 animate-bounce hover:scale-105">Get Your First Video Ad <span className="ml-2">→</span></a>
      </div>
    </section>
  );
}
