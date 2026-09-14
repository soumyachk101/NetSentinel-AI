"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";

const VIDEO_URL =
  "https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260809_132544_b6ef0174-ed95-45ad-9a2f-ccb8acfbdce8.mp4";

export default function HomePage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [openAccordion, setOpenAccordion] = useState<string | null>(null);

  const v1Ref = useRef<HTMLVideoElement>(null);
  const v2Ref = useRef<HTMLVideoElement>(null);
  const v3Ref = useRef<HTMLVideoElement>(null);
  const probeRef = useRef<HTMLDivElement>(null);

  // Sync body class for mobile nav animations
  useEffect(() => {
    if (mobileMenuOpen) {
      document.body.classList.add("nav-open");
      if (v3Ref.current) {
        v3Ref.current.play().catch(() => {});
      }
    } else {
      document.body.classList.remove("nav-open");
    }
    return () => {
      document.body.classList.remove("nav-open");
    };
  }, [mobileMenuOpen]);

  // Window listeners for menu close
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMobileMenuOpen(false);
    };
    const handleResize = () => {
      if (window.innerWidth > 1023) setMobileMenuOpen(false);
    };
    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("resize", handleResize);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("resize", handleResize);
    };
  }, []);

  // Triple Video Synced Playback & Autoplay Fallback
  useEffect(() => {
    const v1 = v1Ref.current;
    const v2 = v2Ref.current;
    const v3 = v3Ref.current;
    const videos = [v1, v2, v3].filter(Boolean) as HTMLVideoElement[];

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion) {
      videos.forEach((v) => {
        v.pause();
        v.removeAttribute("autoplay");
      });
      return;
    }

    const onTimeUpdate = () => {
      if (!v1) return;
      const masterTime = v1.currentTime;
      [v2, v3].forEach((v) => {
        if (v && Math.abs(v.currentTime - masterTime) > 0.12) {
          try {
            v.currentTime = masterTime;
          } catch {}
        }
      });
    };

    if (v1) {
      v1.addEventListener("timeupdate", onTimeUpdate);
      const playPromise = v1.play();
      if (playPromise !== undefined) {
        playPromise
          .then(() => {
            if (v2) v2.play().catch(() => {});
            if (v3) v3.play().catch(() => {});
          })
          .catch(() => {
            const onFirstTouch = () => {
              videos.forEach((v) => v.play().catch(() => {}));
            };
            document.addEventListener("pointerdown", onFirstTouch, {
              once: true,
            });
          });
      }
    }

    return () => {
      if (v1) v1.removeEventListener("timeupdate", onTimeUpdate);
    };
  }, []);

  // WAAPI One-Shot Entrance Choreography
  useEffect(() => {
    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion || !document.documentElement.animate) {
      document.documentElement.classList.remove("intro");
      return;
    }

    document.documentElement.classList.add("intro");

    const EXPO = "cubic-bezier(.16,1,.3,1)";
    const QUINT = "cubic-bezier(.22,1,.36,1)";
    const QUART = "cubic-bezier(.25,1,.5,1)";
    const TYPE = "cubic-bezier(.22,.85,.24,1)";

    const startChoreography = () => {
      const probe = probeRef.current;
      const scaleFactor = probe ? probe.offsetWidth / 100 : 1;
      const isPhone = window.innerWidth <= 599;
      const speed = isPhone ? 0.86 : 1.0;
      const t = (sec: number) => sec * 1000 * speed;

      const logoWrap = document.querySelector(".logo-wrap");
      const navLinks = Array.from(
        document.querySelectorAll(".main-nav .stage-nav-item, .main-nav > .stage-nav-link")
      );
      const burger = document.querySelector(".burger-btn");
      const btnTop = document.querySelector(".stage-btn-top");
      const headlineSpans = Array.from(
        document.querySelectorAll("h1.stage-hero-title .ln > span")
      );
      const subcopy = document.querySelector(".stage-subcopy");
      const btnCta = document.querySelector(".stage-btn-cta");
      const rules = Array.from(document.querySelectorAll(".stage-stat-rule"));
      const nums = Array.from(document.querySelectorAll(".stage-stat-num"));
      const labs = Array.from(document.querySelectorAll(".stage-stat-lab"));

      const allAnimators: Animation[] = [];

      // 0.00s — Logo
      if (logoWrap) {
        allAnimators.push(
          logoWrap.animate(
            [
              { opacity: 0, transform: "scale(0.9)" },
              { opacity: 1, transform: "scale(1)" },
            ],
            { duration: t(0.7), delay: t(0.0), easing: EXPO, fill: "forwards" }
          )
        );
      }

      // 0.12s — Nav links
      navLinks.forEach((link, i) => {
        allAnimators.push(
          link.animate(
            [
              { opacity: 0, transform: `translateY(${7 * scaleFactor}px)` },
              { opacity: 1, transform: "translateY(0)" },
            ],
            {
              duration: t(0.62),
              delay: t(0.12 + i * 0.055),
              easing: QUINT,
              fill: "forwards",
            }
          )
        );
      });

      // 0.18s — Burger button
      if (burger) {
        allAnimators.push(
          burger.animate(
            [{ opacity: 0 }, { opacity: 1 }],
            { duration: t(0.55), delay: t(0.18), easing: QUART, fill: "forwards" }
          )
        );
      }

      // 0.28s — Top button
      if (btnTop) {
        allAnimators.push(
          btnTop.animate(
            [
              { clipPath: "inset(0 100% 0 0)" },
              { clipPath: "inset(0 0% 0 0)" },
            ],
            { duration: t(0.66), delay: t(0.28), easing: EXPO, fill: "forwards" }
          )
        );
      }

      // 0.34s — Headline lines
      headlineSpans.forEach((span, i) => {
        allAnimators.push(
          span.animate(
            [
              { transform: "translateY(120%)" },
              { transform: "translateY(0%)" },
            ],
            {
              duration: t(0.98),
              delay: t(0.34 + i * 0.09),
              easing: TYPE,
              fill: "forwards",
            }
          )
        );
      });

      // 0.74s — Subcopy
      if (subcopy) {
        allAnimators.push(
          subcopy.animate(
            [
              { opacity: 0, transform: `translateY(${14 * scaleFactor}px)` },
              { opacity: 1, transform: "translateY(0)" },
            ],
            { duration: t(0.72), delay: t(0.74), easing: QUINT, fill: "forwards" }
          )
        );
      }

      // 0.90s — Hero CTA
      if (btnCta) {
        allAnimators.push(
          btnCta.animate(
            [
              { clipPath: "inset(0 100% 0 0)" },
              { clipPath: "inset(0 0% 0 0)" },
            ],
            { duration: t(0.7), delay: t(0.9), easing: EXPO, fill: "forwards" }
          )
        );
      }

      // 0.98s — Rules
      rules.forEach((rule, i) => {
        allAnimators.push(
          rule.animate(
            [{ transform: "scaleY(0)" }, { transform: "scaleY(1)" }],
            {
              duration: t(0.6),
              delay: t(0.98 + i * 0.07),
              easing: QUART,
              fill: "forwards",
            }
          )
        );
      });

      // 1.04s — Numbers
      nums.forEach((num, i) => {
        allAnimators.push(
          num.animate(
            [
              { opacity: 0, transform: `translateY(${12 * scaleFactor}px)` },
              { opacity: 1, transform: "translateY(0)" },
            ],
            {
              duration: t(0.66),
              delay: t(1.04 + i * 0.085),
              easing: QUINT,
              fill: "forwards",
            }
          )
        );
      });

      // 1.10s — Labels
      labs.forEach((lab, i) => {
        allAnimators.push(
          lab.animate(
            [
              { opacity: 0, transform: `translateY(${10 * scaleFactor}px)` },
              { opacity: 1, transform: "translateY(0)" },
            ],
            {
              duration: t(0.62),
              delay: t(1.1 + i * 0.085),
              easing: QUINT,
              fill: "forwards",
            }
          )
        );
      });

      const maxDur = t(1.1 + 2 * 0.085 + 0.62 + 0.1);
      const finishChoreography = () => {
        document.documentElement.classList.remove("intro");
        allAnimators.forEach((a) => {
          try {
            a.commitStyles();
            a.cancel();
          } catch {
            a.cancel();
          }
        });
      };

      const timerId = setTimeout(finishChoreography, maxDur);
      const safetyId = setTimeout(finishChoreography, 4000);

      return () => {
        clearTimeout(timerId);
        clearTimeout(safetyId);
        document.documentElement.classList.remove("intro");
      };
    };

    if (document.fonts && document.fonts.ready) {
      document.fonts.ready
        .then(() => {
          requestAnimationFrame(startChoreography);
        })
        .catch(() => {
          setTimeout(startChoreography, 500);
        });
    } else {
      setTimeout(startChoreography, 100);
    }
  }, []);

  const toggleAccordion = (name: string) => {
    setOpenAccordion((prev) => (prev === name ? null : name));
  };

  return (
    <>
      <div className="probe" ref={probeRef} id="probe" />

      {/* SVG Definitions for color-grading video LUT filter */}
      <svg className="svgdefs" aria-hidden="true">
        <defs>
          <filter id="grade" colorInterpolationFilters="sRGB">
            <feComponentTransfer>
              <feFuncR
                type="table"
                tableValues="0.0018 0.0105 0.0154 0.0228 0.0307 0.0404 0.0485 0.0585 0.0719 0.0923 0.1205 0.1466 0.1657 0.1866 0.2197 0.2405 0.2485 0.2921 0.3362 0.3465 0.3472 0.3781 0.3781 0.4078 0.4199 0.4391 0.4604 0.4763 0.4798 0.5197 0.5473 0.5720 0.5995 0.6048 0.6232 0.6322 0.6483 0.6734 0.7201 0.7201 0.7410 0.7707 0.7707 0.7790 0.8084 0.8084 0.8390 0.8595 0.8707 0.8870 0.8993 0.9085 0.9132 0.9132 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9238 0.9300"
              />
              <feFuncG
                type="table"
                tableValues="0.0023 0.0106 0.0159 0.0250 0.0333 0.0445 0.0535 0.0620 0.0707 0.0827 0.0936 0.1063 0.1214 0.1402 0.1678 0.1727 0.2029 0.2176 0.2461 0.2757 0.2814 0.3050 0.3415 0.3692 0.3826 0.3884 0.4617 0.4617 0.4617 0.4643 0.4643 0.4808 0.5706 0.6005 0.6005 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6524 0.6664 0.6805 0.6945 0.7086 0.7227 0.7367 0.7508 0.7648 0.7789 0.7929 0.8070 0.8211 0.8351 0.8492 0.8632 0.8773 0.8913 0.9054 0.9195 0.9300"
              />
              <feFuncB
                type="table"
                tableValues="0.0021 0.0110 0.0187 0.0311 0.0377 0.0466 0.0584 0.0706 0.0791 0.0924 0.1039 0.1145 0.1316 0.1464 0.1614 0.1719 0.1887 0.2014 0.2247 0.2458 0.2954 0.2954 0.3089 0.3938 0.3938 0.3988 0.3988 0.4581 0.4581 0.4762 0.4762 0.4763 0.5374 0.5560 0.5813 0.5813 0.5813 0.5813 0.5835 0.5969 0.6104 0.6238 0.6373 0.6507 0.6642 0.6777 0.6911 0.7046 0.7181 0.7315 0.7449 0.7584 0.7719 0.7853 0.7988 0.8123 0.8257 0.8391 0.8526 0.8661 0.8795 0.8930 0.9065 0.9199 0.9300"
              />
            </feComponentTransfer>
          </filter>

          <filter id="grade2" colorInterpolationFilters="sRGB">
            <feComponentTransfer>
              <feFuncR
                type="table"
                tableValues="0.0016 0.0092 0.0136 0.0201 0.0270 0.0356 0.0427 0.0515 0.0633 0.0812 0.1060 0.1290 0.1458 0.1642 0.1933 0.2116 0.2187 0.2570 0.2959 0.3049 0.3055 0.3327 0.3327 0.3589 0.3695 0.3864 0.4052 0.4191 0.4222 0.4573 0.4816 0.5034 0.5276 0.5322 0.5484 0.5563 0.5705 0.5926 0.6337 0.6337 0.6521 0.6782 0.6782 0.6855 0.7114 0.7114 0.7383 0.7564 0.7662 0.7806 0.7914 0.7995 0.8036 0.8036 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8129 0.8184"
              />
              <feFuncG
                type="table"
                tableValues="0.0015 0.0069 0.0103 0.0163 0.0216 0.0289 0.0348 0.0403 0.0460 0.0538 0.0608 0.0691 0.0789 0.0911 0.1091 0.1123 0.1319 0.1414 0.1600 0.1792 0.1829 0.1983 0.2220 0.2400 0.2487 0.2525 0.3001 0.3001 0.3001 0.3018 0.3018 0.3125 0.3709 0.3903 0.3903 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4241 0.4332 0.4423 0.4514 0.4606 0.4698 0.4789 0.4880 0.4971 0.5063 0.5154 0.5246 0.5337 0.5428 0.5520 0.5611 0.5702 0.5793 0.5885 0.5977 0.6045"
              />
              <feFuncB
                type="table"
                tableValues="0.0013 0.0066 0.0112 0.0187 0.0226 0.0280 0.0350 0.0424 0.0475 0.0554 0.0623 0.0687 0.0790 0.0878 0.0968 0.1031 0.1132 0.1208 0.1348 0.1475 0.1772 0.1772 0.1853 0.2363 0.2363 0.2393 0.2393 0.2749 0.2749 0.2857 0.2857 0.2858 0.3224 0.3336 0.3488 0.3488 0.3488 0.3488 0.3501 0.3581 0.3662 0.3743 0.3824 0.3904 0.3985 0.4066 0.4147 0.4228 0.4309 0.4389 0.4469 0.4550 0.4631 0.4712 0.4793 0.4874 0.4954 0.5035 0.5116 0.5197 0.5277 0.5358 0.5439 0.5519 0.5580"
              />
            </feComponentTransfer>
          </filter>
        </defs>
      </svg>

      <main className="screen">
        {/* Layer 1: Primary Graded Plate */}
        <div className="bg">
          <video
            ref={v1Ref}
            autoPlay
            muted
            loop
            playsInline
            preload="auto"
            src={VIDEO_URL}
          />
        </div>

        {/* Layer 2: Second Graded Lift Pass */}
        <div className="bg2">
          <video
            ref={v2Ref}
            autoPlay
            muted
            loop
            playsInline
            preload="auto"
            src={VIDEO_URL}
          />
        </div>

        {/* Layer 3: Responsive Atmospheric Scrim */}
        <div className="scrim" />

        {/* Layer 4: Precision Scaled UI Frame */}
        <div className="stage-frame">
          {/* Header */}
          <header className="stage-header">
            <Link href="/" className="logo-wrap" title="NetSentinel AI">
              <svg
                className="logo-svg"
                viewBox="0 0 46 46"
                fill="none"
                stroke="#fff"
                strokeWidth="3"
                strokeLinecap="square"
                strokeLinejoin="miter"
              >
                <g transform="rotate(0 23 23)">
                  <path d="M23 0V19.5" />
                  <path d="M14 10.2L23 19.2L32 10.2" />
                </g>
                <g transform="rotate(90 23 23)">
                  <path d="M23 0V19.5" />
                  <path d="M14 10.2L23 19.2L32 10.2" />
                </g>
                <g transform="rotate(180 23 23)">
                  <path d="M23 0V19.5" />
                  <path d="M14 10.2L23 19.2L32 10.2" />
                </g>
                <g transform="rotate(270 23 23)">
                  <path d="M23 0V19.5" />
                  <path d="M14 10.2L23 19.2L32 10.2" />
                </g>
              </svg>
            </Link>

            <nav className="main-nav" aria-label="Main Navigation">
              <Link href="#overview" className="stage-nav-link">
                Overview
              </Link>

              <div className="stage-nav-item">
                <Link href="/explain" className="stage-nav-link">
                  <span>Forecasting</span>
                  <svg className="nav-chev" viewBox="0 0 11 6">
                    <path d="M1 1L5.5 5L10 1" />
                  </svg>
                </Link>
                <div className="stage-nav-dropdown">
                  <Link href="/explain" className="stage-dropdown-link">
                    World Models (LSTM)
                  </Link>
                  <Link href="/explain" className="stage-dropdown-link">
                    Transformer Dynamics
                  </Link>
                  <Link href="/docs" className="stage-dropdown-link">
                    Temporal State Vectors
                  </Link>
                </div>
              </div>

              <div className="stage-nav-item">
                <Link href="/analyze" className="stage-nav-link">
                  <span>Pipeline</span>
                  <svg className="nav-chev" viewBox="0 0 11 6">
                    <path d="M1 1L5.5 5L10 1" />
                  </svg>
                </Link>
                <div className="stage-nav-dropdown">
                  <Link href="/analyze" className="stage-dropdown-link">
                    46 Flow Feature Ingestion
                  </Link>
                  <Link href="/analyze" className="stage-dropdown-link">
                    MITRE ATT&CK Mapping
                  </Link>
                  <Link href="/explain" className="stage-dropdown-link">
                    SHAP & LIME Interpretability
                  </Link>
                </div>
              </div>

              <Link href="/analyze" className="stage-nav-link">
                Console
              </Link>
            </nav>

            <button
              type="button"
              className="burger-btn"
              aria-label={mobileMenuOpen ? "Close menu" : "Open menu"}
              aria-expanded={mobileMenuOpen}
              onClick={() => setMobileMenuOpen((prev) => !prev)}
            >
              <span className="b-bar b1" />
              <span className="b-bar b2" />
              <span className="b-bar b3" />
            </button>

            <Link href="/analyze" className="stage-btn stage-btn-top" aria-label="Launch Console">
              <span>Launch Console</span>
              <svg className="stage-btn-arrow" viewBox="0 0 21.5 18">
                <path d="M0 9H20.1" />
                <path d="M12.1 1L20.1 9L12.1 17" />
              </svg>
            </Link>
          </header>

          <div className="sp-a" />

          {/* Hero Section */}
          <section className="stage-hero" id="overview">
            <h1 className="stage-hero-title">
              <span className="ln">
                <span>Attack forecasting built into</span>
              </span>
              <span className="ln">
                <span>every network layer</span>
              </span>
            </h1>

            <p className="stage-subcopy">
              Engineered to forecast, explain, and neutralize
              <br />
              multi-stage breaches before perimeter collapse.
            </p>

            <Link href="/analyze" className="stage-btn stage-btn-cta" aria-label="Launch Console">
              <span>Launch Console</span>
              <svg className="stage-btn-arrow" viewBox="0 0 21.5 18">
                <path d="M0 9H20.1" />
                <path d="M12.1 1L20.1 9L12.1 17" />
              </svg>
            </Link>
          </section>

          <div className="sp-b" />

          {/* Stats Section */}
          <section className="stage-stats">
            <div className="stage-stats-grid">
              <div className="stage-stat-item s1">
                <div className="stage-stat-num">96.4%</div>
                <div className="stage-stat-lab">Accuracy</div>
              </div>

              <div className="stage-stat-rule r1" />

              <div className="stage-stat-item s2">
                <div className="stage-stat-num">50K+</div>
                <div className="stage-stat-lab">Flows Analyzed</div>
              </div>

              <div className="stage-stat-rule r2" />

              <div className="stage-stat-item s3">
                <div className="stage-stat-num">&lt;200ms</div>
                <div className="stage-stat-lab">Forecast Latency</div>
              </div>
            </div>
          </section>

          <div className="sp-c" />
        </div>

        {/* Layer 5: Mobile Menu Overlay */}
        <div
          className="stage-menu-overlay"
          role="dialog"
          aria-modal="true"
          aria-label="Site Navigation"
        >
          <div className="stage-menu-tex">
            <video
              ref={v3Ref}
              muted
              loop
              playsInline
              preload="auto"
              src={VIDEO_URL}
            />
          </div>
          <div className="stage-menu-rule" />

          <div className="stage-menu-content">
            <div className="stage-menu-eyebrow">NETSENTINEL AI</div>

            <ul className="stage-menu-list">
              <li className="stage-menu-item">
                <Link
                  href="#overview"
                  className="stage-mrow"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Overview
                </Link>
              </li>

              <li
                className={`stage-menu-item ${
                  openAccordion === "forecasting" ? "open" : ""
                }`}
              >
                <div
                  className="stage-mrow"
                  onClick={() => toggleAccordion("forecasting")}
                >
                  <span>Forecasting</span>
                  <svg className="stage-mrow-chev" viewBox="0 0 11 6">
                    <path d="M1 1L5.5 5L10 1" />
                  </svg>
                </div>
                <ul className="stage-menu-sublist">
                  <li>
                    <Link
                      href="/explain"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      World Models (LSTM)
                    </Link>
                  </li>
                  <li>
                    <Link
                      href="/explain"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      Transformer Dynamics
                    </Link>
                  </li>
                  <li>
                    <Link
                      href="/docs"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      Temporal State Vectors
                    </Link>
                  </li>
                </ul>
              </li>

              <li
                className={`stage-menu-item ${
                  openAccordion === "pipeline" ? "open" : ""
                }`}
              >
                <div
                  className="stage-mrow"
                  onClick={() => toggleAccordion("pipeline")}
                >
                  <span>Pipeline</span>
                  <svg className="stage-mrow-chev" viewBox="0 0 11 6">
                    <path d="M1 1L5.5 5L10 1" />
                  </svg>
                </div>
                <ul className="stage-menu-sublist">
                  <li>
                    <Link
                      href="/analyze"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      46 Flow Features
                    </Link>
                  </li>
                  <li>
                    <Link
                      href="/analyze"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      MITRE ATT&CK Mapping
                    </Link>
                  </li>
                  <li>
                    <Link
                      href="/explain"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      SHAP & LIME Explanations
                    </Link>
                  </li>
                </ul>
              </li>

              <li className="stage-menu-item">
                <Link
                  href="/docs"
                  className="stage-mrow"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Documentation
                </Link>
              </li>
            </ul>
          </div>

          <div className="stage-menu-footer">
            <Link
              href="/analyze"
              className="stage-btn-menu"
              onClick={() => setMobileMenuOpen(false)}
            >
              <span>Launch Console</span>
              <svg className="stage-btn-arrow" viewBox="0 0 21.5 18">
                <path d="M0 9H20.1" />
                <path d="M12.1 1L20.1 9L12.1 17" />
              </svg>
            </Link>
            <div className="stage-menu-note">
              96.4% Accuracy &nbsp;/&nbsp; &lt;200ms Latency
            </div>
          </div>
        </div>
      </main>
    </>
  );
}
