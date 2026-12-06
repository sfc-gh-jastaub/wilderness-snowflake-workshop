'use client';

/**
 * The two pieces of UI every static sample needs. Copied from the staub-asset-hub-add-new-project skill
 * and restyled with the planner's own tokens (gold on the card background, the app's muted text).
 *
 *   <SampleGate>   wrap the app's root content (layout.tsx). Live build or no password: renders children.
 *                  Not used here: the planner's sample is public.
 *   <SampleRibbon> on every screen, near the top: says the data was recorded, links the guide.
 *
 * The planner has no AI surface, so the ribbon and the banner's "Recorded <date>" are the only labels.
 */
import { useEffect, useState, type ReactNode } from 'react';
import { capturedAt, EXPIRES, GUIDE_URL, LOCKED, resetSample, resumeUnlock, SAMPLE, unlock } from './sample';

const ink = '#0b1726';
const muted = '#5b6b7c';
const accent = '#0b3d2e';

export function SampleRibbon({ onReset }: { onReset?: () => void }) {
  const [when, setWhen] = useState<string | null>(null);
  useEffect(() => {
    if (SAMPLE) void capturedAt().then(setWhen);
  }, []);
  if (!SAMPLE) return null;
  const date = when ? new Date(when).toLocaleDateString('en-AU', { day: 'numeric', month: 'short', year: 'numeric' }) : null;
  return (
    <div
      role="note"
      className="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-xl border border-dashed border-gold/70 bg-gold/10 px-4 py-2 text-[13px] text-muted-foreground"
    >
      <strong className="font-semibold text-gold-foreground">Static sample</strong>
      <span className="min-w-0 flex-1">
        Recorded from a live run on Snowflake{date ? ` on ${date}` : ''} and replayed here. Nothing you do leaves
        this browser.
      </span>
      <button
        type="button"
        onClick={() => {
          resetSample();
          onReset?.();
          location.reload();
        }}
        className="font-semibold text-foreground underline-offset-4 hover:underline"
      >
        Start over
      </button>
      <a href={GUIDE_URL} className="font-semibold text-foreground underline-offset-4 hover:underline">
        About this demo ↗
      </a>
    </div>
  );
}

export function SampleGate({ children, title = 'This demo is password protected' }: { children: ReactNode; title?: string }) {
  const [state, setState] = useState<'checking' | 'locked' | 'open'>(SAMPLE && LOCKED ? 'checking' : 'open');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (state === 'checking') void resumeUnlock().then((ok) => setState(ok ? 'open' : 'locked'));
  }, [state]);

  if (state === 'open') return <>{children}</>;
  if (state === 'checking') return null;

  const expired = EXPIRES ? new Date(`${EXPIRES}T23:59:59`) < new Date() : false;
  return (
    <main style={{ minHeight: '100vh', display: 'grid', placeItems: 'center', background: '#f3f6f9', color: ink, fontFamily: 'system-ui, sans-serif' }}>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setError('');
          if (await unlock(password)) setState('open');
          else setError('That password did not open the demo.');
        }}
        style={{ width: 380, padding: 28, borderRadius: 12, background: '#fff', boxShadow: '0 8px 30px rgb(11 23 38 / 0.12)' }}
      >
        <h1 style={{ margin: 0, fontSize: 20 }}>{title}</h1>
        <p style={{ color: muted, fontSize: 14 }}>
          {expired ? 'This demo link has expired. Ask the person who shared it for a new one.' : 'Enter the password you were given.'}
        </p>
        <label style={{ display: 'block', fontSize: 13, fontWeight: 600, marginTop: 14 }}>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoFocus
            disabled={expired}
            style={{ display: 'block', width: '100%', marginTop: 6, height: 38, padding: '0 10px', borderRadius: 8, border: '1px solid #cfd8e1' }}
          />
        </label>
        {error ? <p style={{ color: '#b42318', fontSize: 13 }}>{error}</p> : null}
        <button
          type="submit"
          disabled={expired || !password}
          style={{ marginTop: 16, height: 38, padding: '0 16px', borderRadius: 8, border: 0, background: accent, color: '#fff', fontWeight: 600, cursor: 'pointer' }}
        >
          Open the demo
        </button>
      </form>
    </main>
  );
}
