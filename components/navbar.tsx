"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Button } from "@/components/ui/button"

export function Navbar() {
  const pathname = usePathname()

  return (
    <nav className="border-b border-border bg-card shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center gap-8">
            <Link href="/" className="text-xl font-bold text-primary">
              HR Manager
            </Link>
            <div className="flex gap-4">
              <Link href="/apply">
                <Button variant={pathname === "/apply" ? "default" : "ghost"} className="rounded-lg">
                  Apply for Job
                </Button>
              </Link>
              <Link href="/dashboard">
                <Button variant={pathname === "/dashboard" ? "default" : "ghost"} className="rounded-lg">
                  HR Dashboard
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </div>
    </nav>
  )
}
