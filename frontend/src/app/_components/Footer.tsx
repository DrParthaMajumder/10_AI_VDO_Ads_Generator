export default function Footer() {
  return (
    <footer className="w-full bg-gradient-to-r from-[#23262F] via-[#282b34] to-[#23262F] text-indigo-200 text-center py-8 border-t-4 border-indigo-500 shadow-xl">
      <div className="flex flex-col items-center gap-2">
        <span className="text-lg font-bold text-indigo-100 tracking-wide">VisionSpot</span>
        <span className="text-xs text-indigo-300">&copy; {new Date().getFullYear()} All rights reserved.</span>
      </div>
    </footer>
  );
}
