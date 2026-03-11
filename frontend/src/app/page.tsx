import HeroSection from "./_components/HeroSection";
import FeaturesSection from "./_components/FeaturesSection";

export default function Home() {
  return (
    <main className="pt-24 flex flex-col items-center bg-gradient-to-br from-[#23262F] via-[#23262F] to-[#181a20] min-h-screen w-full">
      <HeroSection />
      <FeaturesSection />   
    </main>
  );
}
