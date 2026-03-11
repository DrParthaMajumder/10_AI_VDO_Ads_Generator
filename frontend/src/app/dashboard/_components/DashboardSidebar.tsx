"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  PlusCircle,
  Video,
  CreditCard,
  Settings,
} from "lucide-react";

const navItems = [
  { name: "Dashboard", icon: LayoutDashboard, href: "/dashboard" },
  { name: "Create Ad", icon: PlusCircle, href: "/dashboard/createAd" },
  { name: "My Videos", icon: Video, href: "/videos" },
  { name: "Billing", icon: CreditCard, href: "/billing" },
  { name: "Settings", icon: Settings, href: "/settings" },
];

import { useState } from "react";
import { EyeOff } from "lucide-react";

export default function DashboardSidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className={`min-h-screen bg-white border-r border-gray-200 flex flex-col px-2 py-6 shadow-sm transition-all duration-300 ${collapsed ? "w-12" : "w-64 px-6"}`}
    >
      {/* Toggle Button - Always visible, top-left */}
      <button
        onClick={() => setCollapsed((prev) => !prev)}
        aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        className="mb-6 mt-16 ml-1 p-0 text-gray-500 hover:text-gray-800 transition-colors focus:outline-none"
        type="button"
      >
        <EyeOff className="w-5 h-5" />
      </button>

      {/* Logo */}
      <div className={`flex items-center gap-3 mb-10 transition-opacity duration-300 ${collapsed ? "opacity-0 pointer-events-none" : "opacity-100"}`}>
        <img src="/logo.svg" alt="Logo" className="h-8 w-8" />
        <span className="text-xl font-bold text-gray-900">
        VisionSpot<span className="text-indigo-600"></span>
        </span>
      </div>

      {/* Create Button */}
      {!collapsed && (
        <Link
          href="/dashboard/createAd"
          className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm py-2 text-center rounded-lg mb-6 transition"
        >
          + Create New Ad Video
        </Link>
      )}

      {/* Navigation */}
      <nav className="flex-1">
        <span className={`uppercase text-xs text-gray-400 font-medium mb-3 block transition-opacity duration-300 ${collapsed ? "opacity-0 pointer-events-none" : "opacity-100"}`}>
          Application
        </span>
        <ul className="space-y-1 text-sm font-medium text-gray-700">
          {navItems.map((item) => (
            <li key={item.name}>
              <Link
                href={item.href}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg transition ${
                  pathname === item.href
                    ? "bg-indigo-100 text-indigo-700"
                    : "hover:bg-gray-100 text-gray-700"
                }`}
              >
                <item.icon className="h-5 w-5" />
                <span className={`transition-all duration-200 ${collapsed ? "w-0 opacity-0 overflow-hidden" : "w-auto opacity-100 ml-2"}`}>
                  {item.name}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </nav>

      {/* Footer / User */}
      <div className={`mt-auto pt-6 text-xs text-gray-400 flex items-center gap-2 transition-opacity duration-300 ${collapsed ? "opacity-0 pointer-events-none" : "opacity-100"}`}>
        <div className="h-7 w-7 rounded-full bg-indigo-500 text-white flex items-center justify-center font-bold">
          N
        </div>
        <span>Username</span>
      </div>
    </aside>
  );
}
