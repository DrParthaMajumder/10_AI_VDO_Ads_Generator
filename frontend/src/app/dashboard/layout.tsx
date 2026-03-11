import DashboardSidebar from "./_components/DashboardSidebar";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex bg-[#f5f6fa] dark:bg-gradient-to-br dark:from-[#23262F] dark:via-[#23262F] dark:to-[#181a20]">
      <DashboardSidebar />
      <main className="flex-1 p-8 overflow-y-auto">
        {children}
      </main>
    </div>
  );
}