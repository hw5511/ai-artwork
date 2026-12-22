import { useLayoutEffect, useRef, useState } from "react"
import type { Screen } from "@/content/schema"
import { NumberBadge } from "./NumberBadge"
import { asset } from "@/lib/utils"
import { BrowserEvidence, DesktopEvidence, TerminalEvidence } from "./EvidenceScreens"

// One switch from screen data to mockup. New screen kinds are added here and in the schema only.
export function ScreenView({ screen }: { screen: Screen }) {
  const [broken, setBroken] = useState<string | null>(null)
  const src = "src" in screen ? (screen.src as string) : ""
  if (src && broken === src) return <MissingShot />
  const onError = () => setBroken(src)
  if (screen.kind === "desktop") return <DesktopEvidence screen={screen}/>
  if (screen.kind === "terminal") return <TerminalEvidence screen={screen}/>
  if (screen.kind === "browser") return <BrowserEvidence screen={screen}><BadgedShot src={screen.src} badges={screen.badges ?? []} onError={onError}/></BrowserEvidence>
  if (screen.kind === "video")
    return (
      <div className="flex h-full min-h-0 items-center justify-center">
        <video
          src={asset(screen.src)}
          poster={screen.poster ? asset(screen.poster) : undefined}
          controls
          playsInline
          loop={screen.loop}
          preload="metadata"
          onError={onError}
          className="size-full object-contain drop-shadow-[0_12px_28px_rgba(16,17,19,0.14)]"
        />
      </div>
    )
  if (!screen.badges?.length)
    return (
      <div className="flex h-full min-h-0 items-center justify-center">
        <img src={asset(screen.src)} alt="" onError={onError} className="size-full object-contain drop-shadow-[0_12px_28px_rgba(16,17,19,0.14)]" />
      </div>
    )
  return <BadgedShot src={screen.src} badges={screen.badges} onError={onError} />
}

// A capture with numbered badges: the picture is scaled to fit its box (up or down, keeping its ratio) and the
// badges are placed in percent of the picture, so they stay on the item at any size.
function BadgedShot({ src, badges, onError }: { src: string; badges: { n: number; x: number; y: number }[]; onError?: () => void }) {
  const box = useRef<HTMLDivElement>(null)
  const [nat, setNat] = useState<[number, number] | null>(null)
  const [size, setSize] = useState<[number, number]>([0, 0])
  useLayoutEffect(() => {
    const el = box.current
    if (!el) return
    const fit = () => setSize([el.clientWidth, el.clientHeight])
    fit()
    const ro = new ResizeObserver(fit)
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  let w = 0, h = 0
  if (nat && size[0] && size[1]) {
    const k = Math.min(size[0] / nat[0], size[1] / nat[1])
    w = nat[0] * k
    h = nat[1] * k
  }
  return (
    <div ref={box} className="flex h-full min-h-0 w-full items-center justify-center">
      <div className="relative shrink-0" style={nat ? { width: w, height: h } : undefined}>
        <img src={asset(src)} alt="" onError={onError} onLoad={(e) => setNat([e.currentTarget.naturalWidth, e.currentTarget.naturalHeight])} className={nat ? "size-full drop-shadow-[0_12px_28px_rgba(16,17,19,0.14)]" : "max-h-full max-w-full"} />
        {nat &&
          badges.map((b, i) => (
            <span key={i} className="absolute z-10 -translate-x-1/2 -translate-y-1/2 rounded-full ring-4 ring-white" style={{ left: `${b.x}%`, top: `${b.y}%` }}>
              <NumberBadge n={b.n} />
            </span>
          ))}
      </div>
    </div>
  )
}

// Shown instead of a broken image icon while a capture has not been added yet.
function MissingShot() {
  return (
    <div className="flex h-full min-h-0 w-full items-center justify-center">
      <div className="flex aspect-video w-full max-w-3xl items-center justify-center rounded-xl border border-dashed border-neutral-300 bg-neutral-50 text-sm text-neutral-500">
        화면 자료 준비 중
      </div>
    </div>
  )
}
