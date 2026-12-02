"""
Original background score, made locally from synthesized tones and filtered noise: no samples,
no third-party audio, so it is our own work and needs no licence. One bed per game world (the
look's 'score' preset), crossfaded at chapter boundaries, with a soft swell into each chapter.
Licensed library music can still be used instead through assets/provenance.json.

The renderer ducks the score under the narration (sidechain), and the review checks how far below
the voice it sits, so music never competes with the narrator.
"""
import hashlib
import json
import os
import subprocess

SCORE_VERSION = "1"
XFADE = 2.0          # seconds of crossfade between chapter beds

# Each preset: ffmpeg lavfi sources and a filter chain; all original synthesis.
PRESETS = {
    # the original pad (episode 1): two detuned low sines + brown noise, slow swell
    "neutral": {
        "sources": ["sine=frequency=55", "sine=frequency=82.6", "anoisesrc=color=brown:amplitude=0.25"],
        "mix": "[0]volume=0.5[a];[1]volume=0.3[b];[2]lowpass=f=400,volume=0.4[c];"
               "[a][b][c]amix=inputs=3:normalize=0,tremolo=f=0.12:d=0.3,lowpass=f=900",
    },
    # Vice City: a soft 1980s synth chord (A minor 7) with slow chorus shimmer
    "neon": {
        "sources": ["aevalsrc='0.16*sin(2*PI*110*t)+0.12*sin(2*PI*130.81*t)+0.12*sin(2*PI*164.81*t)"
                    "+0.1*sin(2*PI*196*t)+0.05*sin(2*PI*220.6*t)+0.04*sin(2*PI*329.6*t)':s=44100",
                    "anoisesrc=color=pink:amplitude=0.05"],
        "mix": "[0]chorus=0.6:0.8:55:0.5:0.25:2,tremolo=f=0.18:d=0.35[a];[1]highpass=f=3000,volume=0.25[b];"
               "[a][b]amix=inputs=2:normalize=0,lowpass=f=2600",
    },
    # San Andreas: warm low D-major pad with a slow, relaxed pulse
    "sunset": {
        "sources": ["aevalsrc='0.18*sin(2*PI*73.42*t)+0.12*sin(2*PI*110*t)+0.1*sin(2*PI*146.83*t)"
                    "+0.07*sin(2*PI*185*t)':s=44100",
                    "anoisesrc=color=brown:amplitude=0.18"],
        "mix": "[0]tremolo=f=0.45:d=0.25[a];[1]lowpass=f=500,volume=0.35[b];"
               "[a][b]amix=inputs=2:normalize=0,lowpass=f=1500",
    },
    # Liberty City: a dark, slightly dissonant drone over filtered industrial noise
    "industrial": {
        "sources": ["aevalsrc='0.2*sin(2*PI*55*t)+0.1*sin(2*PI*58.27*t)+0.08*sin(2*PI*82.41*t)':s=44100",
                    "anoisesrc=color=brown:amplitude=0.35"],
        "mix": "[0]tremolo=f=0.1:d=0.4[a];[1]bandpass=f=180:w=120,volume=0.5[b];"
               "[a][b]amix=inputs=2:normalize=0,lowpass=f=700",
    },
    # GTA Advance: a quiet, rounded square-wave arpeggio (handheld chiptune feel)
    "chip": {
        "sources": ["aevalsrc='0.07*sgn(sin(2*PI*(220*(1+0.25*eq(mod(floor(t*4),4),1)+0.5*eq(mod(floor(t*4),4),2)"
                    "+1*eq(mod(floor(t*4),4),3)))*t))*exp(-3*mod(t,0.25))':s=44100",
                    "aevalsrc='0.12*sin(2*PI*55*t)':s=44100"],
        "mix": "[0]lowpass=f=2200,volume=0.8[a];[1]volume=1[b];[a][b]amix=inputs=2:normalize=0",
    },
}


def _run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)


def make_bed(preset, seconds, path):
    """One preset's bed, `seconds` long, faded in and out."""
    p = PRESETS.get(preset) or PRESETS["neutral"]
    args = []
    for src in p["sources"]:
        args += ["-f", "lavfi", "-i", f"{src}:duration={seconds:.2f}" if src.startswith(("sine", "anoise"))
                 else src.replace(":s=44100", f":s=44100:d={seconds:.2f}")]
    fade = min(XFADE, seconds / 3)
    chain = f"{p['mix']},afade=t=in:d={fade:.2f},afade=t=out:st={max(seconds - fade, 0):.2f}:d={fade:.2f}[o]"
    _run(args + ["-filter_complex", chain, "-map", "[o]", "-ar", "44100", "-ac", "1", path])
    return path


def make_swell(path, seconds=1.2):
    """A soft filtered-noise swell that leads into a new chapter (sound design, original)."""
    _run(["-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.5:duration={seconds}",
          "-af", f"highpass=f=500,lowpass=f=4000,afade=t=in:d={seconds * 0.8:.2f}:curve=exp,"
                 f"afade=t=out:st={seconds * 0.8:.2f}:d={seconds * 0.2:.2f},volume=0.35",
          "-ar", "44100", "-ac", "1", path])
    return path


def plan(sections):
    """sections: [(start, end, preset)] in order. Neighbouring sections with the same preset merge."""
    out = []
    for s, e, p in sections:
        if out and out[-1][2] == p:
            out[-1] = (out[-1][0], e, p)
        else:
            out.append((s, e, p))
    return out


def build_score(sections, total, out_dir, swells=True):
    """Writes the full score (cached by its plan) and returns its path."""
    sections = plan(sections)
    key = hashlib.sha256(json.dumps([SCORE_VERSION, round(total, 2), swells,
                                     [(round(s, 2), round(e, 2), p) for s, e, p in sections]]).encode()).hexdigest()[:16]
    out = os.path.join(out_dir, f"score_{key}.m4a")
    if os.path.exists(out):
        return out
    os.makedirs(out_dir, exist_ok=True)
    inputs, filt, labels = [], [], []
    for i, (s, e, p) in enumerate(sections):
        start = max(0.0, s - (XFADE / 2 if i else 0))
        end = min(total, e + (XFADE / 2 if i < len(sections) - 1 else 0))
        bed = make_bed(p, max(end - start, 1.0), os.path.join(out_dir, f"bed_{key}_{i}.wav"))
        inputs += ["-i", bed]
        filt.append(f"[{len(labels)}]adelay={int(start * 1000)}:all=1[s{len(labels)}]")
        labels.append(f"[s{len(labels)}]")
    if swells and len(sections) > 1:
        sw = make_swell(os.path.join(out_dir, "swell.wav"))
        for s, _, _ in sections[1:]:
            inputs += ["-i", sw]
            filt.append(f"[{len(labels)}]adelay={int(max(s - 1.0, 0) * 1000)}:all=1[s{len(labels)}]")
            labels.append(f"[s{len(labels)}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{total:.2f},"
                                  f"loudnorm=I=-31:TP=-9:LRA=11[o]")
    _run(inputs + ["-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-c:a", "aac",
                   "-b:a", "160k", out + ".part.m4a"])
    os.replace(out + ".part.m4a", out)
    for f in os.listdir(out_dir):
        if f.startswith(f"bed_{key}_"):
            os.remove(os.path.join(out_dir, f))
    return out
