import {useEffect, useState} from 'react';
import {Minus} from 'lucide-react';
import {desktopPlatform, isDesktop, minimizeWindow} from './desktop';

export function MinimizeWindow() {
  const [linux, setLinux] = useState(false);
  const [error, setError] = useState(false);
  useEffect(() => {
    if (!isDesktop()) return;
    let disposed = false;
    void desktopPlatform().then(platform => {if (!disposed) setLinux(platform === 'linux');}).catch(() => {});
    return () => {disposed = true;};
  }, []);
  if (!linux) return null;
  return <>
    <button className="textButton" aria-label="Minimize window"
      title="Minimize window; connected devices stay active" onClick={() => {
        setError(false);
        void minimizeWindow().catch(() => setError(true));
      }}><Minus aria-hidden="true" /></button>
    {error ? <span className="desktopError" role="alert">Could not minimize the window.</span> : null}
  </>;
}
