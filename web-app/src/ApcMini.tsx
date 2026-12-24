import glyphs from '../../src/pad_lattice/devices/compact_glyphs.json';
import {tokenColor} from './surfaceModel';
import type {SurfaceView, VisualFrame} from './types';

export const apcProfile = 'akai/apc/mini-mk2';
const faderPositions = [21, 33, 47, 59, 72, 59, 47, 33, 21];

// Keep the 5x7 artwork identical to the MIDI renderer. The action buttons
// occupy the first five pads of row 0, not the red Track buttons below.
export function apcToken(view: SurfaceView, frame: VisualFrame, row: number, column: number) {
  if (column === 7) return frame.selectors[row];
  if (column === 6) return frame.statuses[row];
  if (column === 5) return 'off';
  if (row === 0) return [frame.actions.approve, frame.actions.reject, frame.overflow,
    frame.actions.retry, frame.actions.stop][column];
  const state = view.selected_state ?? 'idle';
  if (glyphs[state][row - 1][column] !== '#') return 'off';
  if (state === 'running' && view.activity_motion && column === 2 * (view.frame % 3)) return 'activity';
  return view.selected_state ? `state:${state}:primary` : 'idle';
}

export function apcRailColor(active: boolean, rail: 'scene' | 'track') {
  if (!active) return tokenColor('off');
  return rail === 'scene' ? '#60da79' : '#f04b51';
}

export function ApcFaders({lights}: {lights?: string[]}) {
  return <div className="apcMixer" aria-label="Track buttons, Shift and nine reserved faders">
    {faderPositions.map((level, index) =>
      <div key={index} className="apcChannel" aria-hidden="true">
        <span className="apcTrack" style={{background: apcRailColor(Boolean(lights?.[index] && lights[index] !== '#000000'), 'track')}} />
        <span className="apcFader"><i style={{top: `${level}%`}} /></span>
      </div>
    )}
  </div>;
}

// The setup thumbnail and the larger documentation diagram use the same pads.
export function ApcIllustration({view, frame, annotated = false}: {
  view: SurfaceView; frame: VisualFrame; annotated?: boolean;
}) {
  return <svg className={annotated ? undefined : 'deviceIllustration'} viewBox="0 0 532 476" role="img"
    aria-label="Akai APC mini MK2: Scene 2 selects Review. The amber exclamation mark requests approval. Approve and Reject are lit at the top left.">
    <rect x="6" y="12" width="520" height="460" rx="8" fill="#080a0c" />
    <rect x="6" y="4" width="520" height="460" rx="8" fill="#da2932" />
    <rect x="15" y="4" width="502" height="460" fill="#222326" />
    <g fill="#edf2f5" fontFamily="sans-serif" fontWeight="bold">
      <text x="32" y="31" fontSize="21">AKAI</text>
      <text x="500" y="31" fontSize="17" textAnchor="end">APC mini MK2</text>
    </g>
    {annotated ? <g fill="#c6ced5" fontSize="12" fontWeight="bold">
      <text x="32" y="56">ACTIONS</text>
      <text x="386" y="56" textAnchor="middle">STATE</text>
      <text x="441" y="56" textAnchor="middle">ID</text>
      <text x="489" y="56" textAnchor="middle">SCENE</text>
    </g> : null}
    {Array.from({length: 8}, (_, row) => <g key={row} transform={`translate(0 ${64 + row * 31})`}>
      {Array.from({length: 8}, (_, column) => <rect key={column} x={32 + column * 55} width="49" height="25" rx="3"
        fill={tokenColor(apcToken(view, frame, row, column))} stroke="#46515a" />)}
      <rect x="477" width="24" height="25" rx="3"
        fill={apcRailColor(frame.selectors[row].endsWith(':selected'), 'scene')} stroke="#56616a" />
      {annotated ? <text x="489" y="18" fontSize="15" fontWeight="bold" textAnchor="middle"
        fill={frame.selectors[row].endsWith(':selected') ? '#0c2b17' : '#c6ced5'}>{row + 1}</text> : null}
    </g>)}
    {annotated ? ['\u2713', '\u00d7', '\u2026', '\u21bb', '\u25a0'].map((symbol, i) =>
      <text key={symbol} x={56.5 + i * 55} y="83" textAnchor="middle" fontSize="19" fontWeight="bold"
        fill={i < 2 ? '#0a1519' : '#929fa9'}>{symbol}</text>) : null}
    {faderPositions.map((level, i) => <g key={i} transform={`translate(${i === 8 ? 489 : 56.5 + i * 55} 322)`}>
      <rect x="-10" width="20" height="20" rx="3" fill="#11171c" stroke="#626971" />
      <rect x="-18" y="35" width="36" height="90" rx="2" fill="#17191c" />
      <path d="M-14 40v84" stroke="#68727b" strokeWidth="5" strokeDasharray="1 9" />
      <rect x="-3" y="35" width="6" height="90" rx="2" fill="#06080a" />
      <rect x="-16" y={34 + level} width="32" height="15" rx="2" fill="#0b0c0e" stroke="#4b5057" />
      <rect x="-15" y={40 + level} width="30" height="3" fill="#c1c6ca" />
    </g>)}
  </svg>;
}
