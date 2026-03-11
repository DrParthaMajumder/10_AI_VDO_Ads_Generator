import Image from "next/image";

const HeroSection = () => {
  return (
    <section className="relative w-full h-64 md:h-80 rounded-xl overflow-hidden shadow-lg mb-8 flex items-center justify-center bg-gradient-to-r from-blue-100 via-white to-blue-100 dark:from-[#23262F] dark:to-[#181a20]">
      <Image
        src="/dashboard_banner.jpg"
        alt="Dashboard Banner"
        layout="fill"
        objectFit="cover"
        className="opacity-80"
        priority
      />
      <div className="relative z-10 text-center px-4">
        <h1 className="text-3xl md:text-5xl font-bold text-gray-900 dark:text-white drop-shadow-lg">
          Welcome to Your Dashboard
        </h1>
        <p className="mt-4 text-lg md:text-2xl text-gray-700 dark:text-gray-200">
          Manage your AI Video Ads efficiently and creatively
        </p>
      </div>
      <div className="absolute inset-0 bg-gradient-to-t from-white/80 via-transparent to-transparent dark:from-[#23262F]/90 pointer-events-none" />
    </section>
  );
};

export default HeroSection;
