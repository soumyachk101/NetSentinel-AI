"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Shield, ArrowRight, Menu, X, Terminal, Cpu } from "lucide-react";

function GitHubIcon({ className = "w-4 h-4" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      width="16"
      height="16"
      stroke="currentColor"
      strokeWidth="2"
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4" />
      <path d="M9 18c-4.51 2-5-2-7-2" />
    </svg>
  );
}

export function LandingHeader() {
  const [scrolled, setScrolled] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 20);
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? "bg-[#0a0e17]/85 backdrop-blur-md border-b border-cyan-500/15 py-3 shadow-[0_4px_30px_rgba(0,0,0,0.5)]"
          : "bg-transparent py-5 border-b border-transparent"
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-3 group">
          <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30 group-hover:border-cyan-400/60 transition-all shadow-[0_0_15px_rgba(6,182,212,0.2)]">
            <Shield className="w-5 h-5 text-cyan-400 group-hover:scale-110 transition-transform" />
            <span className="absolute -top-1 -right-1 w-2.5 h-2.5 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(6,182,212,0.8)]" />
          </div>
          <div className="flex flex-col">
            <span className="font-grotesk font-bold text-lg text-slate-100 tracking-tight flex items-center gap-1.5">
              NetSentinel
              <span className="text-cyan-400">AI</span>
            </span>
            <span className="text-[10px] text-slate-400 font-mono tracking-wider uppercase -mt-1">
              Autonomous SOC Defense
            </span>
          </div>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex items-center gap-8">
          <Link
            href="#features"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            Features
          </Link>
          <Link
            href="#pipeline"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            Forecasting Pipeline
          </Link>
          <Link
            href="/analyze"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            Live Dashboard
          </Link>
          <Link
            href="/explain"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            Explainable AI
          </Link>
          <Link
            href="/docs"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            Docs
          </Link>
          <Link
            href="/faq"
            className="text-sm text-slate-300 hover:text-cyan-400 transition-colors font-medium"
          >
            FAQ
          </Link>
        </nav>

        {/* Action Buttons */}
        <div className="hidden sm:flex items-center gap-4">
          <a
            href="https://github.com/soumyachk101/NetSentinel-AI"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 px-3.5 py-2 rounded-lg border border-slate-700/60 bg-slate-900/60 hover:border-cyan-500/40 text-slate-300 hover:text-cyan-400 text-xs font-mono transition-all"
            aria-label="GitHub Repository"
          >
            <GitHubIcon className="w-4 h-4" />
            <span>GitHub</span>
          </a>

          <Link
            href="/analyze"
            className="group relative inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-semibold text-sm hover:shadow-[0_0_20px_rgba(6,182,212,0.4)] transition-all hover:scale-[1.02]"
          >
            <span>Launch Console</span>
            <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
          </Link>
        </div>

        {/* Mobile menu toggle */}
        <button
          type="button"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="md:hidden p-2 text-slate-400 hover:text-cyan-400 focus:outline-none"
          aria-label="Toggle navigation menu"
        >
          {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
        </button>
      </div>

      {/* Mobile dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden px-4 pt-3 pb-6 bg-[#0a0e17]/95 border-b border-cyan-500/20 backdrop-blur-xl">
          <nav className="flex flex-col gap-3">
            <Link
              href="#features"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              Features
            </Link>
            <Link
              href="#pipeline"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              Forecasting Pipeline
            </Link>
            <Link
              href="/analyze"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              Live Dashboard
            </Link>
            <Link
              href="/explain"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              Explainable AI
            </Link>
            <Link
              href="/docs"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              Docs
            </Link>
            <Link
              href="/faq"
              onClick={() => setMobileMenuOpen(false)}
              className="px-3 py-2 rounded-md text-sm text-slate-300 hover:text-cyan-400 hover:bg-slate-900/50"
            >
              FAQ
            </Link>
            <div className="pt-2 flex flex-col gap-2">
              <Link
                href="/analyze"
                onClick={() => setMobileMenuOpen(false)}
                className="w-full text-center py-2.5 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-semibold text-sm"
              >
                Launch Console
              </Link>
              <a
                href="https://github.com/soumyachk101/NetSentinel-AI"
                target="_blank"
                rel="noopener noreferrer"
                className="w-full text-center py-2 rounded-lg border border-slate-800 text-slate-400 text-xs font-mono"
              >
                View on GitHub
              </a>
            </div>
          </nav>
        </div>
      )}
    </header>
  );
}
