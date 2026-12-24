#!/usr/bin/env node
/**
 * KenFlow Open Edit - 本地一键高清镜头渲染器 v0.15 (零依赖字体安全版)
 * 支持三类真实镜头：
 *  1) 纯动效信息卡（2D 极简高级卡 / 2.5D 多层景深立体卡），自动渲染加粗中文主标题、副标题、大号数字 metric、组件角标与动态推进光条
 *  2) 用户实拍视频素材（支持 media_start / duration 精确裁切 + 底部防遮挡叠字条）
 *  3) 用户截图/产品图片（Ken Burns 平滑推镜 + 底部高清叠字，彻底告别死停 PPT）
 *
 * 自动探测 Windows / macOS / Linux 系统内置中文字体，采用 UTF-8 textfile 传入 drawtext，
 * 100% 避开 Windows Fontconfig 与引号转义报错，确保任何电脑一键跑通！
 */
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

function parseArgs(argv) {
  const args = { plan: "", out: "output/clips", width: 1920, height: 1080, fps: 30 };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === "--plan") args.plan = argv[++i];
    else if (argv[i] === "--out") args.out = argv[++i];
    else if (argv[i] === "--vertical") { args.width = 1080; args.height = 1920; }
  }
  return args;
}

function findCjkFont(bold = true) {
  const candidates = bold
    ? [
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
      ]
    : [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
      ];
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return "";
}

function escapeFilterPath(p) {
  return p.replace(/\\/g, "/").replace(/:/g, "\\:").replace(/'/g, "\\'");
}

function wrapText(text, maxChars) {
  const clean = String(text || "").trim();
  if (!clean) return "";
  const lines = [];
  for (const rawLine of clean.split(/\r?\n/)) {
    let cur = "";
    let weight = 0;
    for (const ch of rawLine) {
      const w = ch.charCodeAt(0) > 255 ? 1.0 : 0.56;
      if (weight + w > maxChars && cur.length > 0) {
        lines.push(cur);
        cur = ch;
        weight = w;
      } else {
        cur += ch;
        weight += w;
      }
    }
    if (cur) lines.push(cur);
  }
  return lines.join("\n");
}

function writeTmpText(tmpDir, name, text) {
  const fp = path.join(tmpDir, name);
  fs.writeFileSync(fp, text, "utf-8");
  return escapeFilterPath(fp);
}

function runFfmpeg(ffArgs) {
  const res = spawnSync("ffmpeg", ["-y", "-loglevel", "error", ...ffArgs], { encoding: "utf-8" });
  if (res.status !== 0) {
    throw new Error(`FFmpeg failed: ${res.stderr || res.error?.message || "unknown error"}`);
  }
}

function main() {
  const args = parseArgs(process.argv);
  if (!args.plan || !fs.existsSync(args.plan)) {
    console.error("[ERR] 请提供有效的 --plan <plan.json> 路径");
    process.exit(1);
  }

  const plan = JSON.parse(fs.readFileSync(args.plan, "utf-8"));
  const isVertical = plan.aspect === "9:16" || args.height > args.width;
  const width = plan.aspect === "9:16" ? 1080 : (plan.width || args.width);
  const height = plan.aspect === "9:16" ? 1920 : (plan.height || args.height);
  const fps = Number(plan.fps || args.fps || 30);
  const outDir = path.resolve(args.out);
  const tmpDir = path.join(outDir, "_txt");
  fs.mkdirSync(tmpDir, { recursive: true });

  const fontBold = findCjkFont(true);
  const fontReg = findCjkFont(false);
  const fontBoldOpt = fontBold ? `fontfile='${escapeFilterPath(fontBold)}':` : "";
  const fontRegOpt = fontReg ? `fontfile='${escapeFilterPath(fontReg)}':` : "";

  const shots = plan.shots || [];
  const manifest = [];

  for (let i = 0; i < shots.length; i++) {
    const shot = shots[i];
    const sid = shot.id || `shot_${String(i + 1).padStart(2, "0")}`;
    const dur = Math.max(1.2, Number(shot.duration) || 3.0);
    const outFile = path.join(outDir, `${String(i + 1).padStart(2, "0")}_${sid}.mp4`);
    const theme = shot.theme === "light" ? "light" : "dark";
    const is25d = String(shot.dimension || "").toUpperCase() === "2.5D";
    const accent = shot.accent || (is25d ? "0x52e5a8" : "0x38bdf8");
    const bgHex = theme === "light" ? "0xf1f5f9" : "0x070b12";
    const cardHex = theme === "light" ? "0xffffff" : "0x101926";
    const textMain = theme === "light" ? "0x0f172a" : "0xf8fafc";
    const textSub = theme === "light" ? "0x475569" : "0x94a3b8";
    const mediaPath = shot.media ? path.resolve(path.dirname(args.plan), shot.media) : "";
    const mediaStart = Math.max(0, Number(shot.media_start || 0));

    const headlineText = wrapText(shot.headline || "", isVertical ? 11 : 18);
    const subtextText = wrapText(shot.subtext || "", isVertical ? 18 : 30);
    const metricText = String(shot.metric || "").trim();
    const badgeText = `${is25d ? "2.5D DEPTH" : "2D MOTION"}  |  ${shot.component || "KENFLOW"}`;

    const fBadge = writeTmpText(tmpDir, `${sid}_badge.txt`, badgeText);
    const fHead = headlineText ? writeTmpText(tmpDir, `${sid}_head.txt`, headlineText) : "";
    const fSub = subtextText ? writeTmpText(tmpDir, `${sid}_sub.txt`, subtextText) : "";
    const fMetric = metricText ? writeTmpText(tmpDir, `${sid}_metric.txt`, metricText) : "";

    const frames = Math.round(dur * fps);

    if (mediaPath && fs.existsSync(mediaPath)) {
      const ext = path.extname(mediaPath).toLowerCase();
      const overlayFilters = [];
      if (fHead) {
        const scrimH = isVertical ? 360 : 230;
        const scrimY = isVertical ? Math.round(height * 0.62) : height - scrimH;
        const headSize = isVertical ? 56 : 52;
        const subSize = isVertical ? 32 : 28;
        overlayFilters.push(
          `drawbox=x=0:y=${scrimY}:w=${width}:h=${scrimH}:color=0x050910@0.68:t=fill`,
          `drawbox=x=${Math.round(width * 0.06)}:y=${scrimY + 28}:w='max(12,(${Math.round(width * 0.22)})*min(1,t/0.45))':h=6:color=${accent}@0.95:t=fill`,
          `drawtext=${fontBoldOpt}textfile='${fHead}':fontcolor=0xffffff:fontsize=${headSize}:line_spacing=12:x=${Math.round(width * 0.06)}:y=${scrimY + 52}:alpha='min(1,t/0.35)'`
        );
        if (fSub) {
          overlayFilters.push(
            `drawtext=${fontRegOpt}textfile='${fSub}':fontcolor=0xcbd5e1:fontsize=${subSize}:line_spacing=8:x=${Math.round(width * 0.06)}:y=${scrimY + (isVertical ? 190 : 140)}:alpha='min(1,max(0,(t-0.18)/0.35))'`
          );
        }
      }
      const tailFade = `fade=t=in:st=0:d=0.22,fade=t=out:st=${Math.max(0.2, dur - 0.22).toFixed(2)}:d=0.22`;

      if ([".mp4", ".mov", ".mkv", ".webm"].includes(ext)) {
        const vf = [
          `scale=${width}:${height}:force_original_aspect_ratio=increase,crop=${width}:${height},fps=${fps}`,
          ...overlayFilters,
          tailFade,
        ].join(",");
        const ffIn = mediaStart > 0 ? ["-ss", String(mediaStart), "-t", String(dur), "-i", mediaPath] : ["-t", String(dur), "-i", mediaPath];
        runFfmpeg([...ffIn, "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", outFile]);
      } else {
        const vf = [
          `scale=${Math.round(width * 1.15)}:${Math.round(height * 1.15)}:force_original_aspect_ratio=increase,crop=${Math.round(width * 1.15)}:${Math.round(height * 1.15)}`,
          `zoompan=z='min(zoom+0.0012,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${frames}:s=${width}x${height}:fps=${fps}`,
          ...overlayFilters,
          tailFade,
        ].join(",");
        runFfmpeg(["-loop", "1", "-i", mediaPath, "-t", String(dur), "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", outFile]);
      }
    } else {
      // 高级动态信息卡：背景网格 + 2.5D 多层景深投影 + 动态滑入粗体中文排版 + 亮色进度光条
      const padX = Math.round(width * (isVertical ? 0.07 : 0.08));
      const padY = Math.round(height * (isVertical ? 0.16 : 0.13));
      const cardW = width - padX * 2;
      const cardH = height - padY * 2;
      const innerX = padX + Math.round(cardW * 0.065);
      const barY = padY + cardH - 44;

      const badgeSize = isVertical ? 26 : 24;
      const headSize = isVertical ? 72 : 76;
      const subSize = isVertical ? 36 : 34;
      const metricSize = isVertical ? 116 : 124;

      const headY = metricText
        ? padY + Math.round(cardH * 0.44)
        : padY + Math.round(cardH * 0.34);
      const subY = metricText
        ? padY + Math.round(cardH * 0.67)
        : padY + Math.round(cardH * 0.60);

      const subColor = theme === "light" ? "0x334155" : "0x94a3b8";
      const badgeTextColor = theme === "light" ? "0x0369a1" : accent;
      const barMaxW = cardW - Math.round(cardW * 0.13);
      const vfParts = [
        `drawgrid=width=96:height=96:thickness=1:color=${theme === "light" ? "0x0f172a@0.05" : "0xffffff@0.04"}`,
        // 2.5D 双层景深投影与背板偏移，拉开立体层次
        is25d ? `drawbox=x=${padX + 26}:y=${padY + 26}:w=${cardW}:h=${cardH}:color=0x000000@0.48:t=fill` : "",
        is25d ? `drawbox=x=${padX - 10}:y=${padY - 10}:w=${cardW}:h=${cardH}:color=${accent}@0.22:t=2` : "",
        // 主卡片底板与描边
        `drawbox=x=${padX}:y=${padY}:w=${cardW}:h=${cardH}:color=${cardHex}@0.97:t=fill`,
        `drawbox=x=${padX}:y=${padY}:w=${cardW}:h=${cardH}:color=${accent}@0.62:t=3`,
        // 左侧品牌高光竖条 + 顶部居中装饰细条（严格居中对齐不越界）
        `drawbox=x=${padX}:y=${padY}:w=12:h=${cardH}:color=${accent}@0.95:t=fill`,
        `drawbox=x=${padX + Math.round(cardW * 0.42)}:y=${padY + 22}:w=${Math.round(cardW * 0.16)}:h=5:color=${accent}@0.75:t=fill`,
        // 组件角标药丸
        `drawbox=x=${innerX}:y=${padY + 64}:w=${Math.min(cardW - 120, isVertical ? 540 : 520)}:h=48:color=${accent}@0.16:t=fill`,
        `drawtext=${fontBoldOpt}textfile='${fBadge}':fontcolor=${badgeTextColor}:fontsize=${badgeSize}:x=${innerX + 22}:y=${padY + 75}:alpha='min(1,t/0.25)'`,
      ];

      if (fMetric) {
        vfParts.push(
          `drawtext=${fontBoldOpt}textfile='${fMetric}':fontcolor=${badgeTextColor}:fontsize=${metricSize}:x=${innerX}:y='${padY + Math.round(cardH * 0.21)}+32*(1-min(1,t/0.38))':alpha='min(1,t/0.35)'`
        );
      }

      if (fHead) {
        vfParts.push(
          `drawtext=${fontBoldOpt}textfile='${fHead}':fontcolor=${textMain}:fontsize=${headSize}:line_spacing=18:x=${innerX}:y='${headY}+40*(1-min(1,t/0.42))':alpha='min(1,t/0.38)'`
        );
      }

      if (fSub) {
        vfParts.push(
          `drawtext=${fontRegOpt}textfile='${fSub}':fontcolor=${subColor}:fontsize=${subSize}:line_spacing=12:x=${innerX}:y='${subY}+24*(1-min(1,max(0,(t-0.18)/0.40)))':alpha='min(1,max(0,(t-0.18)/0.40))'`
        );
      }

      // 底部严格对齐进度底座 + 实时动画推进条（使用 overlay 的真实时间 t）+ 极缓镜头推近防死停
      vfParts.push(
        `drawbox=x=${innerX}:y=${barY}:w=${barMaxW}:h=8:color=${theme === "light" ? "0x0f172a@0.10" : "0xffffff@0.09"}:t=fill`
      );
      const baseChain = vfParts.filter(Boolean).join(",");
      const fc = [
        `[0:v]${baseChain}[card]`,
        `color=c=${accent}:s=${barMaxW}x8:r=${fps}:d=${dur.toFixed(2)}[bar]`,
        `[card][bar]overlay=x='${innerX}-${barMaxW}+(${barMaxW}*min(1,t/${dur.toFixed(2)}))':y=${barY}:shortest=1[withbar]`,
        // 清理左侧溢出进度条区域并做柔和进出场淡变
        `[withbar]drawbox=x=0:y=${barY - 2}:w=${innerX}:h=14:color=${bgHex}@1.0:t=fill,` +
          `drawbox=x=${padX}:y=${barY - 2}:w=${innerX - padX}:h=14:color=${cardHex}@0.97:t=fill,` +
          `drawbox=x=${padX}:y=${barY - 2}:w=12:h=14:color=${accent}@0.95:t=fill,` +
          `fade=t=in:st=0:d=0.22,fade=t=out:st=${Math.max(0.2, dur - 0.22).toFixed(2)}:d=0.22[vout]`,
      ].join(";");

      runFfmpeg([
        "-f", "lavfi",
        "-i", `color=c=${bgHex}:s=${width}x${height}:r=${fps}:d=${dur.toFixed(2)}`,
        "-filter_complex", fc,
        "-map", "[vout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
        outFile,
      ]);
    }

    manifest.push({ id: sid, component: shot.component, duration: dur, file: outFile });
    console.log(`[OK] 渲染完成 (${i + 1}/${shots.length}): ${path.basename(outFile)} [${shot.component}]`);
  }

  fs.writeFileSync(path.join(outDir, "rendered_manifest.json"), JSON.stringify(manifest, null, 2), "utf-8");
  console.log(`=== 全部 ${shots.length} 个镜头渲染完成 -> ${outDir} ===`);
}

main();
