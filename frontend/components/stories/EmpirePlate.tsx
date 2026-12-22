import { useId, type ReactNode } from "react";
import { EmpireEmblem } from "@/components/icons/EmpireEmblem";
import { cn } from "@/lib/utils";

/**
 * Each empire's own drawn plate: a building or thing it is known by, in flat
 * cut layers. It stands on the map at the chosen capital, beside the empire's
 * name, and in for any story whose painting is not made yet. The hour of day
 * and the side the light comes from follow `seed`, so a shelf of twenty is not
 * one picture twenty times. 300x400, ground at y = 330.
 */
interface Hour {
  sky: [string, string];
  sun: string;
  far: string;
  mid: string;
  near: string;
  water: [string, string];
  /** Laid over the building so it belongs to the hour. */
  cast: string;
  stars?: boolean;
}

const HOURS: Hour[] = [
  { sky: ["#F0806E", "#FFE2A8"], sun: "#FFF6DC", far: "#E59A8C", mid: "#B9627A", near: "#6E2F5A", water: ["#F2A58C", "#A6527A"], cast: "rgb(255 170 120 / 0.12)" },
  { sky: ["#3FB4D0", "#E4F6DA"], sun: "#FFF4B8", far: "#8FD0B8", mid: "#4BA58C", near: "#1C6A66", water: ["#6FD0D4", "#1F8FA6"], cast: "rgb(255 255 255 / 0)" },
  { sky: ["#40237E", "#FF8E5A"], sun: "#FFD36E", far: "#A34C8C", mid: "#6A3485", near: "#331A58", water: ["#E0716A", "#4A2A80"], cast: "rgb(110 30 110 / 0.24)" },
  { sky: ["#0A1040", "#3A62AE"], sun: "#F6F2DA", far: "#30509A", mid: "#203A7C", near: "#0E1A4A", water: ["#3F6CB8", "#142660"], cast: "rgb(16 28 100 / 0.46)", stars: true },
];

/** A tier with sloping sides: lit on the left, shaded on the right. */
function Tier({ x = 150, top, foot, y, h, lit, shade }: { x?: number; top: number; foot: number; y: number; h: number; lit: string; shade: string }) {
  return (
    <>
      <path d={`M${x - top / 2} ${y}h${top}L${x + foot / 2} ${y + h}h${-foot}Z`} fill={lit} />
      <path d={`M${x + top * 0.14} ${y}H${x + top / 2}L${x + foot / 2} ${y + h}H${x + foot * 0.14}Z`} fill={shade} />
    </>
  );
}

function Dome({ x, y, r, lit, shade, tall = 1 }: { x: number; y: number; r: number; lit: string; shade: string; tall?: number }) {
  const ry = r * tall;
  return (
    <>
      <path d={`M${x - r} ${y}A${r} ${ry} 0 0 1 ${x + r} ${y}Z`} fill={lit} />
      <path d={`M${x + r * 0.1} ${y - ry * 0.99}A${r} ${ry} 0 0 1 ${x + r} ${y}H${x + r * 0.42}Q${x + r * 0.5} ${y - ry * 0.7} ${x + r * 0.1} ${y - ry * 0.99}Z`} fill={shade} />
    </>
  );
}

const span = (n: number) => Array.from({ length: n }, (_, i) => i);

/** Pallava storeyed tower: each floor has a cornice and a row of little shrines. */
function Vimana({ x, base, floors, width, floor }: { x: number; base: number; floors: number; width: number; floor: number }) {
  const [lit, shade, line] = ["#F0C08A", "#C07F62", "#8A4A4A"];
  const at = (i: number) => width * (1 - (i / (floors + 1.2)) * 0.92);
  const crown = base - floors * floor;
  return (
    <>
      {span(floors).map((i) => {
        const [w, y] = [at(i), base - (i + 1) * floor];
        return (
          <g key={i}>
            <Tier x={x} top={w * 0.86} foot={w * 0.9} y={y} h={floor} lit={lit} shade={shade} />
            <Tier x={x} top={w * 0.9} foot={w} y={y} h={floor * 0.24} lit="#FFDCA8" shade="#D69870" />
            {span(5 - Math.min(3, Math.floor(i / 2))).map((k, _, all) => (
              <rect key={k} x={x + ((k + 0.5) / all.length - 0.5) * w * 0.8 - 2.5} y={y + floor * 0.46} width={5} height={floor * 0.54} rx={2.5} fill={line} />
            ))}
          </g>
        );
      })}
      <Dome x={x} y={crown} r={at(floors) * 0.56} lit="#FFDCA8" shade="#D69870" tall={1.15} />
      <path d={`M${x} ${crown - at(floors) * 0.56 * 1.15 - 15}v16`} stroke={line} strokeWidth="3.5" strokeLinecap="round" />
    </>
  );
}

const palm = (x: number, y: number, h: number, fill: string, lean = 1) => (
  <g key={`${x}-${h}`} fill="none" stroke={fill} strokeLinecap="round">
    <path d={`M${x} ${y}q${lean * 3} ${-h * 0.5} ${lean * 12} ${-h}`} strokeWidth="4.5" />
    {[-165, -135, -100, -70, -35, -8].map((a) => {
      const [c, s] = [Math.cos((a * Math.PI) / 180), Math.sin((a * Math.PI) / 180)];
      const [px, py] = [x + lean * 12, y - h];
      return <path key={a} d={`M${px} ${py}q${c * 17} ${s * 20} ${c * 33} ${s * 15 + 13}`} strokeWidth="6" />;
    })}
  </g>
);

const waves = (y: number, color: string, shift: number) => (
  <path d={`M${-40 + shift} ${y}${span(10).map(() => "q9.500 -11 19 0t19 0").join("")}V400H-40Z`} fill={color} />
);

const SCENES: Partial<Record<string, (hour: Hour) => ReactNode>> = {
  // The Shore Temple at Mamallapuram, with the tide in.
  "pallava-empire": (h) => (
    <>
      <Vimana x={218} base={322} floors={5} width={78} floor={21} />
      <Vimana x={126} base={326} floors={7} width={132} floor={26} />
      <path d="M22 326h256v14H22Z" fill="#8A4A4A" />
      {waves(344, h.water[0], 0)}
      {waves(358, "#FFFFFF66", 14)}
      {waves(363, h.water[1], 14)}
    </>
  ),
  // The great stupa at Amaravati behind its railing and gateway.
  "satavahana-empire": (h) => (
    <>
      <Dome x={150} y={296} r={112} lit="#FFF0D2" shade="#E2B98E" tall={0.98} />
      <path d="M52 243q98 34 196 0" fill="none" stroke="#C98A04" strokeWidth="7" strokeDasharray="1 12" strokeLinecap="round" />
      <path d="M66 214q84 26 168 0" fill="none" stroke="#C98A04" strokeWidth="2.500" />
      <Tier top={40} foot={40} y={164} h={24} lit="#FFE1AC" shade="#D49C66" />
      <path d="M126 164h48M150 164V112" stroke="#9A5A2A" strokeWidth="4" strokeLinecap="round" />
      {[[116, 15], [129, 21], [143, 27]].map(([y, r]) => (
        <path key={y} d={`M${150 - r} ${y}Q150 ${y - 14} ${150 + r} ${y}Z`} fill="#E0A800" />
      ))}
      <Tier top={244} foot={252} y={290} h={42} lit="#F3CE96" shade="#CF9763" />
      <g stroke="#8E4E28" strokeWidth="5" strokeLinecap="round">
        <path d="M18 312h264M18 324h264" strokeWidth="4" />
        {span(14).map((i) => <path key={i} d={`M${20 + i * 20} 304v32`} />)}
      </g>
      <g fill="#7A3B22">
        <path d="M112 238h10v98h-10ZM178 238h10v98h-10Z" />
        {[232, 252, 272].map((y) => (
          <path key={y} d={`M92 ${y + 3}q-6 -9 3 -10q55 -10 110 0q9 1 3 10q-58 -9 -116 0Z`} />
        ))}
      </g>
      <path d="M0 336h300v64H0Z" fill={h.near} />
      <path d="M118 336h64l34 64H84Z" fill="#F3CE96" opacity="0.8" />
    </>
  ),
  // A soapstone shrine on its star-shaped platform.
  "hoysala-empire": (h) => {
    const [lit, shade, dark] = ["#A9C4AE", "#6D9189", "#345457"];
    return (
      <>
        {span(8).map((i) => {
          const w = 104 - i * 10.5;
          const y = 226 - i * 15;
          return (
            <g key={i}>
              <path d={`M${150 - w / 2} ${y}${span(6).map(() => `l${w / 12} -9l${w / 12} 9`).join("")}v9h${-w}Z`} fill={lit} />
              <path d={`M${150 + w / 6} ${y}${span(2).map(() => `l${w / 12} -9l${w / 12} 9`).join("")}v9h${-w / 3}Z`} fill={shade} />
              <path d={`M${150 - w / 2} ${y + 6}h${w}v3h${-w}Z`} fill={dark} opacity="0.5" />
            </g>
          );
        })}
        <Dome x={150} y={114} r={16} lit={lit} shade={shade} />
        <path d="M150 99V84" stroke="#E0A800" strokeWidth="4" strokeLinecap="round" />
        <path d="M44 243q8-12 24-13h164q16 1 24 13Z" fill={lit} />
        <path d="M174 230h58q16 1 24 13h-76Z" fill={shade} />
        <path d="M58 243h184v56H58Z" fill={dark} />
        {/* Pillars turned on a lathe. */}
        {span(6).map((i) => {
          const x = 72 + i * 31.200;
          return (
            <g key={i} fill={i > 3 ? shade : lit}>
              <path d={`M${x - 8} 243h16v5h-16ZM${x - 5} 248h10l3 7l-3 6h-10l-3-6ZM${x - 3.500} 261h7v9h-7ZM${x - 7} 270h14q-2 14-4 16h-6q-2-2-4-16ZM${x - 8} 286h16v13h-16Z`} />
            </g>
          );
        })}
        {[0, 1, 2].map((i) => {
          const [y, half] = [299 + i * 13, 112 + i * 14];
          const n = 14;
          const step = (half * 2) / n;
          return (
            <path
              key={i}
              d={`M${150 - half} ${y}h${half * 2}v7${span(n).map((k) => `l${-step} ${k % 2 ? -6 : 6}`).join("")}Z`}
              fill={i % 2 ? shade : lit}
            />
          );
        })}
        <path d="M0 340q150-14 300 0v60H0Z" fill={h.near} />
        <path d="M128 334h44l24 66h-92Z" fill={shade} opacity="0.75" />
      </>
    );
  },
  // The stone gateway of Warangal, with the sun in it.
  "kakatiya-dynasty": (h) => {
    const [lit, shade, dark] = ["#F2A08E", "#BC5A6C", "#74284C"];
    return (
      <>
        <circle cx="150" cy="252" r="46" fill={h.sun} />
        <path d="M0 318q70-26 150-10t150-8v40H0Z" fill={h.mid} />
        {[[76, 24], [116, 14], [170, 14], [200, 24]].map(([x, w]) => (
          <g key={x}>
            <path d={`M${x} 176h${w}v158h${-w}Z`} fill={lit} />
            <path d={`M${x + w * 0.62} 176h${w * 0.38}v158h${-w * 0.38}Z`} fill={shade} />
            {[204, 236, 268, 300].map((y) => <path key={y} d={`M${x - 2.500} ${y}h${w + 5}v5h${-w - 5}Z`} fill={dark} opacity="0.55" />)}
          </g>
        ))}
        {/* Brackets that sweep out past the pillars. */}
        <path d="M76 196q-6-20-46-24q14-6 46-6ZM224 196q6-20 46-24q-14-6-46-6Z" fill={shade} />
        <path d="M100 196q4-14 22-18h56q18 4 22 18q-10-8-22-8h-56q-12 0-22 8Z" fill={shade} />
        <path d="M30 172q-10-3-8-13h256q2 10-8 13Z" fill={lit} />
        <path d="M182 172v-13h96q2 10-8 13Z" fill={shade} />
        <path d="M44 159v-15h212v15Z" fill={dark} />
        {span(9).map((i) => <circle key={i} cx={58 + i * 23} cy={151.500} r="4.500" fill={lit} />)}
        <path d="M34 144h232l-10-13H44Z" fill={lit} />
        <path d="M182 144h84l-10-13h-76Z" fill={shade} />
        {/* The swan on either end. */}
        {[1, -1].map((s) => (
          <path key={s} transform={`translate(150 0) scale(${s} 1)`} d="M70 131q-2-14 12-15q8 0 11 5q3-10-2-17q-1-7 6-7q5 0 8 5l-6 1q5 13 0 28Z" fill={s > 0 ? shade : lit} />
        ))}
        <path d="M0 332q150-10 300 0v68H0Z" fill={h.near} />
        <path d="M114 331h72l40 69H74Z" fill={lit} opacity="0.55" />
      </>
    );
  },
  // Rockets over the river fort at Srirangapatna.
  "mysore-kingdom": (h) => (
    <>
      {[["M58 236C78 150 128 96 196 82", 196, 82, 78], ["M96 240C110 186 150 146 214 140", 214, 140, 84], ["M36 232C44 128 84 66 132 46", 132, 46, 64]].map(([d, x, y, turn]) => (
        <g key={String(d)}>
          <path d={String(d)} fill="none" stroke="#FFE9B8" strokeWidth="9" strokeLinecap="round" opacity="0.32" />
          <path d={String(d)} fill="none" stroke="#FFD36E" strokeWidth="3" strokeLinecap="round" strokeDasharray="1 7" />
          <g transform={`translate(${x} ${y}) rotate(${turn})`}>
            <path d="M-4.500 0h9v-20l-4.500-11-4.500 11Z" fill="#E8542F" />
            <path d="M0 0v26" stroke="#7A3B22" strokeWidth="2.500" strokeLinecap="round" />
          </g>
        </g>
      ))}
      {palm(262, 262, 84, h.near)}
      {palm(238, 262, 56, h.near, -1)}
      <path d="M0 262h300v68H0Z" fill="#D9A06A" />
      <path d="M0 262h300v9H0Z" fill="#F4C98C" />
      {span(16).map((i) => <path key={i} d={`M${i * 20 - 6} 262v-9q6.500-9 13 0v9Z`} fill="#F4C98C" />)}
      {[50, 218].map((x) => (
        <g key={x}>
          <Tier x={x + 16} top={48} foot={58} y={238} h={92} lit="#F4C98C" shade="#BE7E54" />
          <path d={`M${x - 10} 238h52v-9h-52Z`} fill="#FFE1AC" />
          {span(4).map((i) => <path key={i} d={`M${x - 9 + i * 13.500} 230v-7q5-7 10 0v7Z`} fill="#FFE1AC" />)}
        </g>
      ))}
      <Tier x={150} top={66} foot={70} y={248} h={82} lit="#FFE1AC" shade="#D69870" />
      <path d="M131 330v-40q4-19 19-24q15 5 19 24v40Z" fill="#5A2340" />
      <path d="M150 248v-34" stroke="#7A3B22" strokeWidth="3" />
      <path d="M150 214l30 7-30 9Z" fill="#A21CAF" />
      {waves(334, h.water[0], 0)}
      {waves(352, h.water[1], 18)}
      {/* The tiger stripe Mysore put on everything it made. */}
      <path d="M0 372h300v28H0Z" fill="#F7A92B" />
      {span(11).map((i) => (
        <path key={i} d={`M${i * 29 + 2} 377q12 3 9 10t10 9q-3-7 0-10t-6-9ZM${i * 29 - 10} 390q5-7 3-14q8 5 5 14Z`} fill="#47143E" />
      ))}
    </>
  ),
  // Kanishka's stupa at Purushapura, with its mast of gilded rings, under the snow mountains.
  "kushan-empire": (h) => (
    <>
      <path d="M-6 306 44 196l24 38 34-62 40 74 38-58 30 44 34-66 62 140Z" fill={h.far} />
      <path d="M44 196l24 38-10 6-9-13-10 14-8-17ZM102 172l22 41-12-6-9 13-9-14-11 8ZM180 188l19 28-11-4-9 11-8-12-9 5ZM244 166l24 54-13-9-10 13-10-14-11 9Z" fill="#FFFFFF" opacity="0.85" />
      <Tier top={228} foot={236} y={294} h={36} lit="#E9DCC8" shade="#A9948F" />
      <path d="M32 290h236v6H32Z" fill="#FFF3DC" />
      <Tier top={166} foot={172} y={258} h={33} lit="#E9DCC8" shade="#A9948F" />
      <path d="M63 254h174v6H63Z" fill="#FFF3DC" />
      <g fill="#7A5F6E">
        {span(7).map((i) => (
          <path key={i} d={`M${44 + i * 32.500} 326v-14q5-9 10 0v14Z`} opacity={i === 3 ? 0 : 1} />
        ))}
        {span(5).map((i) => (
          <path key={i} d={`M${78 + i * 34} 286v-12q5-8 10 0v12Z`} opacity={i === 2 ? 0 : 1} />
        ))}
      </g>
      <Tier top={112} foot={112} y={226} h={29} lit="#F6E8D0" shade="#B9A296" />
      <path d="M92 222h116v5H92Z" fill="#C98A04" />
      <Dome x={150} y={223} r={53} lit="#FFF3DC" shade="#CDB5A4" tall={0.96} />
      <Tier top={34} foot={26} y={158} h={16} lit="#E9DCC8" shade="#A9948F" />
      <path d="M150 160V44" stroke="#8A5A12" strokeWidth="4" strokeLinecap="round" />
      {span(11).map((i) => {
        const [w, y] = [52 - i * 3.800, 150 - i * 9];
        return (
          <g key={i}>
            <path d={`M${150 - w / 2} ${y}q${w / 2} -9 ${w} 0Z`} fill="#FFCB45" />
            <path d={`M150 ${y - 4.500}q${w * 0.3} 0 ${w / 2} 4.500H150Z`} fill="#DB8E12" />
          </g>
        );
      })}
      <path d="M150 46l20 6-20 7Z" fill="#3B46D9" />
      <path d="M0 330h300v70H0Z" fill={h.near} />
      <path d="M132 256h36l12 74h-60Z" fill="#FFF3DC" />
      {span(8).map((i) => (
        <path key={i} d={`M${130.500 - i * 1.500} ${265 + i * 8.500}h${39 + i * 3}`} stroke="#B9A296" strokeWidth="2" />
      ))}
      <path d="M120 330h60l34 70H86Z" fill="#FFF3DC" opacity="0.6" />
    </>
  ),
  // The pillared bath at Mohenjo-daro, with the brick town stepping up behind.
  "indus-valley": (h) => (
    <>
      {[[8, 214, 58, 60], [70, 196, 50, 78], [122, 178, 58, 96], [182, 200, 48, 74], [232, 216, 62, 58]].map(([x, y, w, t]) => (
        <g key={x}>
          <path d={`M${x} ${y}h${w}v${t}h${-w}Z`} fill="#C9764F" />
          <path d={`M${x + w * 0.6} ${y}H${x + w}v${t}H${x + w * 0.6}Z`} fill="#F0B878" />
          <path d={`M${x - 3} ${y - 6}h${w + 6}v7h${-w - 6}Z`} fill="#FFDDA6" />
          <path d={`M${x + 9} ${y + 16}h7v11h-7ZM${x + w * 0.7} ${y + 16}h7v11h-7Z`} fill="#6B3440" />
        </g>
      ))}
      <path d="M0 268h300v132H0Z" fill="#B2674A" />
      {span(9).map((i) => (
        <g key={i}>
          <path d={`M${20 + i * 31} 252h13v46h-13Z`} fill="#A4543F" />
          <path d={`M${28 + i * 31} 252h5v46h-5Z`} fill="#F3B57A" />
        </g>
      ))}
      <path d="M8 242h284v12H8Z" fill="#FFDDA6" />
      <path d="M8 254h284v4H8Z" fill="#6B3440" opacity="0.5" />
      <path d="M40 298h220l40 92H0Z" fill="#E9A86C" />
      <path d="M62 312h176l28 70H34Z" fill="#8A4840" />
      <path d="M70 318h160l24 60H46Z" fill={h.water[1]} />
      <path d="M70 318h160l7 18H63Z" fill={h.water[0]} opacity="0.7" />
      {span(5).map((i) => <path key={i} d={`M${118 - i * 4} ${312 + i * 9}h${64 + i * 8}l3 7h${-70 - i * 8}Z`} fill={i % 2 ? "#D79460" : "#FFDCA4"} />)}
    </>
  ),
  // A timber city gate of the Ganga plain, thatched and barrel-roofed.
  "mahajanapadas": (h) => (
    <>
      {span(17).map((i) => (
        <g key={i}>
          <path d={`M${i * 18 - 2} 332v-78l8-13 8 13v78Z`} fill="#7A4A36" />
          <path d={`M${i * 18 + 8} 254h4v78h-4Z`} fill="#D99258" opacity="0.6" />
        </g>
      ))}
      <path d="M0 270h300v7H0ZM0 306h300v7H0Z" fill="#3C2230" />
      <path d="M88 158h124v176H88Z" fill="#5A2F38" />
      <path d="M118 334V214q32-40 64 0v120Z" fill="#FFCF8C" />
      <path d="M126 334V220q24-28 48 0v114Z" fill="#FFF0C4" />
      {[84, 184].map((x) => (
        <g key={x}>
          <path d={`M${x} 160h32v174h-32Z`} fill="#8A5238" />
          <path d={`M${x + 20} 160h12v174h-12Z`} fill="#E09A5C" />
          <path d={`M${x - 3} 186h38v6h-38ZM${x - 3} 226h38v6h-38Z`} fill="#3C2230" />
        </g>
      ))}
      <path d="M72 152h156v12H72Z" fill="#3C2230" />
      <path d="M76 152q-4-54 74-66q78 12 74 66Z" fill="#8E463A" />
      <path d="M150 86q78 12 74 66h-34q2-44-40-66Z" fill="#E0843F" />
      {span(7).map((i) => <path key={i} d={`M${90 + i * 20} 152q${(i - 3) * 4} -36 ${(3 - i) * 14} -62`} fill="none" stroke="#5A2F38" strokeWidth="2" opacity="0.6" />)}
      {[118, 150, 182].map((x) => <path key={x} d={`M${x - 3} 92q3-14 3-20q0 6 3 20Z`} fill="#FFCB45" />)}
      <path d="M0 332h300v68H0Z" fill={h.near} />
      <path d="M118 332h64l46 68H72Z" fill="#E2AA72" opacity="0.85" />
    </>
  ),
  // The Bhutanatha shrine at Badami, on its steps in the lake below the red cliffs.
  "chalukya-empire": (h) => (
    <>
      <path d="M0 336V136l22-6 6-18h34l8 14 30-4 6 26 14 4v184Z" fill="#C9603F" />
      <path d="M300 336V116l-24 4-10-14h-30l-6 22-26 6-4 30-12 6v166Z" fill="#E0804C" />
      <path d="M18 150q6 90-2 186h12q2-90-10-186ZM62 140q8 90 0 196h14q-2-100-14-196ZM250 124q-8 100 2 212h12q-8-100-14-212ZM214 150q-6 90 0 186h10q-6-90-10-186Z" fill="#8F3B3A" opacity="0.6" />
      <path d="M12 226h62v34H12Z" fill="#3A1A2C" />
      <path d="M8 220h70v7H8ZM8 258h70v7H8Z" fill="#F0A870" />
      {span(5).map((i) => <path key={i} d={`M${13 + i * 14} 226h5v34h-5Z`} fill="#D98456" />)}
      <path d="M94 262h112v52H94Z" fill="#A8564A" />
      <path d="M156 262h50v52h-50Z" fill="#F3B27C" />
      <path d="M106 314v-34h12v34ZM128 314v-34h12v34ZM166 314v-34h12v34ZM186 314v-34h12v34Z" fill="#5A2638" />
      <path d="M145 314v-38h15v38Z" fill="#FFCF7A" />
      <path d="M86 254h128v9H86Z" fill="#FFDCAE" />
      {span(5).map((i) => (
        <g key={i}>
          <Tier top={88 - i * 14} foot={96 - i * 14} y={238 - i * 18} h={17} lit="#F3B27C" shade="#C0705A" />
          <path d={`M${100 + i * 7} ${234 - i * 18}h${100 - i * 14}v5h${-100 + i * 14}Z`} fill="#FFDCAE" />
        </g>
      ))}
      <Dome x={150} y={163} r={19} lit="#FFDCAE" shade="#D99A70" tall={1.1} />
      <path d="M150 143v-13" stroke="#FFCB45" strokeWidth="4" strokeLinecap="round" />
      {span(4).map((i) => <path key={i} d={`M${78 - i * 9} ${313 + i * 7}h${144 + i * 18}v7h${-144 - i * 18}Z`} fill={i % 2 ? "#A8604C" : "#FFD3A0"} />)}
      {waves(346, h.water[0], 0)}
      {waves(366, h.water[1], 14)}
    </>
  ),
  // The stepped brick shrine at Somapura, hung with clay plaques, over the wet fields.
  "pala-empire": (h) => (
    <>
      {palm(22, 326, 116, h.near)}
      {palm(284, 326, 140, h.near, -1)}
      {[[236, 288, 44, 11], [176, 248, 40, 8], [120, 210, 38, 5], [72, 176, 34, 3]].map(([w, y, t, n]) => (
        <g key={w}>
          <Tier top={w} foot={w + 10} y={y} h={t} lit="#E88F56" shade="#B45A40" />
          <path d={`M${146 - w / 2} ${y - 5}h${w + 8}v7h${-w - 8}Z`} fill="#FFD9A6" />
          {span(n).map((i) => <path key={i} d={`M${150 - w / 2 + ((i + 0.5) * w) / n - 4} ${y + t * 0.42}h8v8h-8Z`} fill="#FFD9A6" />)}
        </g>
      ))}
      <path d="M140 210v-22q10-14 20 0v22Z" fill="#4C2233" />
      <path d="M106 173h88l-14-16h-60Z" fill="#C9643F" />
      <Dome x={150} y={158} r={26} lit="#F0A066" shade="#B45A40" tall={1.1} />
      <path d="M150 130V96" stroke="#FFCB45" strokeWidth="4" strokeLinecap="round" />
      {span(4).map((i) => <path key={i} d={`M${137 + i * 3} ${126 - i * 7}q${13 - i * 3} -7 ${26 - i * 6} 0Z`} fill="#FFCB45" />)}
      <path d="M130 248h40l20 84h-80Z" fill="#FFD9A6" />
      {span(9).map((i) => <path key={i} d={`M${128 - i * 2} ${255 + i * 9}h${44 + i * 4}`} stroke="#A4604A" strokeWidth="2" />)}
      <path d="M0 332h300v68H0Z" fill="#7DB85A" />
      <path d="M0 342q150-8 300 0M0 354q150-8 300 0" fill="none" stroke="#4F8F48" strokeWidth="2.500" />
      {waves(372, h.water[1], 6)}
      <path d="M196 368q26 14 74 0q-6 18-20 18h-34q-14 0-20-18Z" fill="#2C1A33" />
      <path d="M233 368v-44" stroke="#2C1A33" strokeWidth="3" />
      <path d="M212 326q21-5 42 0q4 18-2 34q-19-5-38 0q4-18-2-34Z" fill="#FFF0D2" />
    </>
  ),
  // Jaipur's Hawa Mahal, all window and no depth.
  "amber-jaipur": (h) => (
    <>
      <path d="M0 330h300v70H0Z" fill={h.near} />
      <path d="M20 330v-74h260v74Z" fill="#D9707A" />
      {[[232, 274, 7], [232, 236, 7], [188, 198, 5], [122, 164, 3], [56, 132, 1]].map(([w, y, n], row) => (
        <g key={y}>
          <path d={`M${150 - w / 2} ${y}h${w}v40h${-w}Z`} fill="#E88088" />
          <path d={`M${150 + w * 0.1} ${y}H${150 + w / 2}v40H${150 + w * 0.1}Z`} fill="#F7A69A" />
          {span(n).map((i) => {
            const x = 150 + (i - (n - 1) / 2) * 33;
            return (
              <g key={i}>
                <path d={`M${x - 13} ${y + 32}v-18h26v18l-7 7h-12Z`} fill="#FBC0AC" />
                <path d={`M${x - 15} ${y + 15}q2-17 15-20q13 3 15 20Z`} fill="#FFE1CC" />
                <path d={`M${x} ${y - 5}v-6`} stroke="#FFCB45" strokeWidth="2.500" strokeLinecap="round" />
                <path d={`M${x - 9} ${y + 30}v-11h5v11ZM${x - 2} ${y + 30}v-11h5v11ZM${x + 5} ${y + 30}v-11h5v11Z`} fill={(i + row) % 3 ? "#8C3A5A" : "#FFE08A"} />
              </g>
            );
          })}
        </g>
      ))}
      <path d="M18 312h264v6H18Z" fill="#FFE1CC" />
      <path d="M134 332v-14q16-14 32 0v14Z" fill="#8C3A5A" />
      <path d="M0 332h300v10H0Z" fill="#F7C9A8" />
      {span(5).map((i) => <path key={i} d={`M${8 + i * 60} 372v-26q22-12 44 0v26Z`} fill={i % 2 ? "#E0A800" : "#C9322B"} opacity="0.9" />)}
      {span(5).map((i) => <path key={i} d={`M${12 + i * 60} 372h36v14h-36Z`} fill="#4A2342" />)}
    </>
  ),
  // Amritsar, gilded in Ranjit Singh's reign, doubled in its pool.
  "sikh-empire": (h) => {
    const temple = (
      <>
        <Tier top={150} foot={150} y={262} h={58} lit="#FFF9EA" shade="#D8CDB8" />
        <Tier top={154} foot={154} y={206} h={56} lit="#FFCB45" shade="#DB8E12" />
        <path d="M66 258h168v7H66ZM66 202h168v7H66Z" fill="#FFE59A" />
        {span(5).map((i) => (
          <g key={i} transform={`translate(${91 + i * 29.500} 0)`}>
            <path d="M-8 256v-22q1-10 8-14q7 4 8 14v22Z" fill="#A85A0A" />
            <path d="M-8 318v-24q1-11 8-15q7 4 8 15v24Z" fill="#8C97B8" />
          </g>
        ))}
        {[84, 216].map((x) => (
          <g key={x}>
            <path d={`M${x - 11} 202v-20h22v20Z`} fill="#DB8E12" />
            <path d={`M${x - 4} 202v-14h8v14Z`} fill="#8A4A0A" />
            <Dome x={x} y={183} r={14} lit="#FFCB45" shade="#DB8E12" />
            <path d={`M${x} 169v-10`} stroke="#FFE59A" strokeWidth="2.500" strokeLinecap="round" />
          </g>
        ))}
        <Tier top={70} foot={76} y={180} h={22} lit="#FFCB45" shade="#DB8E12" />
        <path d="M112 180c-13-28 8-46 38-60c30 14 51 32 38 60Z" fill="#FFCB45" />
        <path d="M157 124c26 14 44 30 31 56h-20q14-30-11-56Z" fill="#DB8E12" />
        <path d="M150 122q-20 28-15 58M150 122q20 28 15 58M150 122v58" fill="none" stroke="#FFE59A" strokeWidth="2" />
        <path d="M150 122v-16" stroke="#FFE59A" strokeWidth="3.500" strokeLinecap="round" />
        <path d="M138 108q12-15 24 0Z" fill="#FFE59A" />
      </>
    );
    return (
      <>
        <path d="M0 318h300v82H0Z" fill={h.water[1]} />
        <g transform="translate(0 494) scale(1 -0.54)" opacity="0.42">{temple}</g>
        {temple}
        <path d="M56 318h188v7H56Z" fill="#FFF9EA" />
        <g stroke="#FFFFFF" strokeLinecap="round" strokeWidth="2.500" opacity="0.4">
          <path d="M20 342h46M92 352h70M196 341h60M30 368h74M150 374h96M240 358h40M16 388h50M110 390h64" />
        </g>
      </>
    );
  },
  // The great tower at Thanjavur, thirteen storeys under one stone cap.
  "chola-empire": (h) => (
    <>
      {palm(38, 330, 92, h.near)}
      {palm(268, 330, 74, h.near, -1)}
      <Vimana x={150} base={330} floors={11} width={128} floor={19} />
      <path d="M12 330v-26h276v26Z" fill="#D69870" />
      <path d="M12 304h276v6H12Z" fill="#FFDCA8" />
      <path d="M134 330v-22q16-14 32 0v22Z" fill="#5A2340" />
      <path d="M0 330h300v70H0Z" fill={h.near} />
      <path d="M124 330h52l30 70H94Z" fill="#FFDCA8" opacity="0.7" />
    </>
  ),
  // One of Ashoka's polished pillars, a lion on its capital.
  "maurya-empire": (h) => (
    <>
      <path d="M196 330v-52q34-46 68 0v52Z" fill={h.near} opacity="0.55" />
      <Tier top={24} foot={32} y={168} h={158} lit="#FFE3B4" shade="#CF9A6A" />
      <path d="M130 168q-4-24 20-26q24 2 20 26Z" fill="#FFE3B4" />
      <path d="M153 142q21 3 17 26h-14Z" fill="#CF9A6A" />
      <path d="M124 142v-11h52v11Z" fill="#CF9A6A" />
      <circle cx="150" cy="136.500" r="4" fill="#C9322B" />
      <circle cx="133" cy="136.500" r="2.500" fill="#C9322B" />
      <circle cx="167" cy="136.500" r="2.500" fill="#C9322B" />
      {/* Seated lion, looking out along the road. */}
      <path d="M128 130q-12-2-10-14q1-6 6-4" fill="none" stroke="#CF9A6A" strokeWidth="3.500" strokeLinecap="round" />
      <path d="M124 131q-1-22 14-32h20l6 32Z" fill="#FFE3B4" />
      <path d="M154 100h10v24q6 1 6 7h-16Z" fill="#CF9A6A" />
      {span(11).map((i) => {
        const a = (i / 11) * Math.PI * 2;
        return <circle key={i} cx={152 + Math.cos(a) * 14} cy={90 + Math.sin(a) * 15} r="6.500" fill="#A8562E" />;
      })}
      <circle cx="152" cy="90" r="15" fill="#C27A48" />
      <path d="M150 78q14-2 18 7l7 4q3 6-3 8l1 4q-2 5-10 4q-14-2-16-12q-1-12 3-15Z" fill="#FFE3B4" />
      <path d="M171 88q5 0 4 4q-3 1-5-1ZM173 98l-9 1" fill="#5A2340" stroke="#5A2340" strokeWidth="1.500" strokeLinecap="round" />
      <circle cx="163" cy="86" r="2" fill="#5A2340" />
      <Tier top={64} foot={92} y={322} h={16} lit="#FFE3B4" shade="#CF9A6A" />
      <path d="M0 336q150-12 300 0v64H0Z" fill={h.near} />
      <path d="M150 336q60 22 8 40t-40 24h70q-6-16 34-32t-26-32Z" fill="#FFE3B4" opacity="0.65" />
    </>
  ),
  // A brick temple with its curving spire, under a sky full of moving lights.
  "gupta-empire": (h) => (
    <>
      <g fill="none" stroke="#FFF6DC" opacity="0.55">
        <ellipse cx="150" cy="150" rx="128" ry="42" transform="rotate(-16 150 150)" strokeWidth="1.500" />
        <ellipse cx="150" cy="150" rx="104" ry="96" strokeWidth="1.200" strokeDasharray="2 6" />
      </g>
      <circle cx="273" cy="114" r="7" fill="#E0A800" />
      <circle cx="58" cy="198" r="4.500" fill="#FFF6DC" />
      {span(9).map((i) => {
        const w = 92 - i * i * 0.92;
        return (
          <g key={i}>
            <Tier top={w - 3} foot={w} y={244 - i * 15} h={13} lit="#F09A5E" shade="#B45A40" />
            <Tier top={w + 4} foot={w + 4} y={256 - i * 15} h={3} lit="#FFD49A" shade="#D98A5C" />
          </g>
        );
      })}
      <ellipse cx="150" cy="120" rx="24" ry="8" fill="#FFD49A" />
      <path d="M150 112V94" stroke="#E0A800" strokeWidth="4" strokeLinecap="round" />
      <Tier top={112} foot={112} y={259} h={58} lit="#F09A5E" shade="#B45A40" />
      <path d="M90 259h120v7H90Z" fill="#FFD49A" />
      <path d="M134 317v-32h32v32Z" fill="#5A2340" />
      <path d="M128 285h44v-6h-44Z" fill="#FFD49A" />
      <Tier top={170} foot={176} y={317} h={18} lit="#FFD49A" shade="#D98A5C" />
      <path d="M0 333q150-12 300 0v67H0Z" fill={h.near} />
      <path d="M126 334h48l22 66h-92Z" fill="#FFD49A" opacity="0.65" />
    </>
  ),
  // The white tomb at Agra, along its channel of water.
  "mughal-empire": (h) => (
    <>
      {[30, 254].map((x) => (
        <g key={x}>
          <Tier x={x + 8} top={11} foot={16} y={156} h={158} lit="#FFFDF4" shade="#D3C6D6" />
          {[186, 226, 266].map((y) => <path key={y} d={`M${x - 2} ${y}h20v4h-20Z`} fill="#BFAFC6" />)}
          <Dome x={x + 8} y={156} r={9} lit="#FFFDF4" shade="#D3C6D6" tall={1.2} />
        </g>
      ))}
      <path d="M112 212c-24-30-2-58 38-88c40 30 62 58 38 88Z" fill="#FFFDF4" />
      <path d="M156 128c38 28 54 56 32 84h-24q22-42-8-84Z" fill="#D3C6D6" />
      <path d="M150 125v-20" stroke="#E0A800" strokeWidth="4" strokeLinecap="round" />
      {[86, 214].map((x) => <Dome key={x} x={x} y={222} r={17} lit="#FFFDF4" shade="#D3C6D6" tall={1.2} />)}
      <path d="M62 314v-92h176v92Z" fill="#FFFDF4" />
      <path d="M200 314v-92h38v92Z" fill="#D3C6D6" />
      <path d="M118 314V206h64v108Z" fill="#FFFFFF" stroke="#CDBFD2" strokeWidth="2" />
      <path d="M128 314v-62q2-22 22-32q20 10 22 32v62Z" fill="#8D7BA6" />
      <path d="M141 314v-32q2-10 9-14q7 4 9 14v32Z" fill="#4A2F6E" />
      {[76, 100, 200, 224].map((x) => (
        <path key={x} d={`M${x - 8} 262v-20q1-8 8-12q7 4 8 12v20ZM${x - 8} 308v-26q1-8 8-12q7 4 8 12v26Z`} fill="#A594B8" />
      ))}
      <path d="M8 314h284v12H8Z" fill="#FFFDF4" />
      <path d="M0 326h300v74H0Z" fill={h.near} />
      <path d="M130 326h40l26 74h-92Z" fill={h.water[0]} />
      {[[112, 344, 18], [94, 378, 26], [188, 344, 18], [206, 378, 26]].map(([x, y, s]) => (
        <path key={`${x}`} d={`M${x} ${y - s * 1.700}q${s * 0.5} ${s} 0 ${s * 1.700}q${-s * 0.5} ${-s * 0.7} 0 ${-s * 1.700}Z`} fill={h.mid} stroke={h.mid} strokeWidth={s * 0.25} strokeLinejoin="round" />
      ))}
    </>
  ),
  // The stone chariot at Hampi among its boulders.
  "vijayanagara-empire": (h) => (
    <>
      <path d="M-8 330q0-44 34-46q8-26 36-18q26 4 24 34q18 8 14 30ZM216 330q-4-34 24-38q10-30 40-24q30 8 32 62Z" fill={h.near} opacity="0.7" />
      {span(4).map((i) => <Tier key={i} top={66 - i * 15} foot={74 - i * 15} y={158 - i * 18} h={18} lit={i % 2 ? "#FFD9A0" : "#F0B070"} shade="#B8704E" />)}
      <Dome x={150} y={104} r={13} lit="#FFD9A0" shade="#B8704E" />
      <path d="M150 90V78" stroke="#E0A800" strokeWidth="4" strokeLinecap="round" />
      <path d="M82 190q8-14 26-14h84q18 0 26 14Z" fill="#FFD9A0" />
      <path d="M170 176h22q18 0 26 14h-48Z" fill="#B8704E" />
      <path d="M94 190h112v66H94Z" fill="#8A4A40" />
      {[96, 116, 172, 192].map((x, i) => <path key={x} d={`M${x} 190h12v10h-3v46h3v10h-12v-10h3v-46h-3Z`} fill={i > 1 ? "#D68F5E" : "#FFD9A0"} />)}
      <path d="M134 256v-46h32v46Z" fill="#47203A" />
      <Tier top={150} foot={158} y={256} h={26} lit="#F0B070" shade="#B8704E" />
      <path d="M71 282h158v9H71Z" fill="#FFD9A0" />
      {[98, 202].map((x) => (
        <g key={x}>
          <circle cx={x} cy="300" r="31" fill="#B8704E" />
          <circle cx={x} cy="300" r="25" fill="#FFD9A0" />
          {span(8).map((k) => <path key={k} d={`M${x} 294q-6-9 0-17q6 8 0 17Z`} transform={`rotate(${k * 45} ${x} 300)`} fill="#0E9F6E" />)}
          <circle cx={x} cy="300" r="6" fill="#8A4A40" />
        </g>
      ))}
      <path d="M0 330h300v70H0Z" fill={h.near} />
      <path d="M40 330h220l22 14H18Z" fill="#F0B070" opacity="0.8" />
    </>
  ),
  // A Sahyadri fort at the end of its long stair.
  "maratha-empire": (h) => (
    <>
      <path d="M0 330L58 236l20-6 22-54h104l26 50 18 8 52 96Z" fill={h.near} />
      <path d="M170 176h34l26 50 18 8 52 96H196l-8-62Z" fill="#00000030" />
      <path d="M92 178v-30h116v30Z" fill="#D9A06A" />
      <path d="M160 178v-30h48v30Z" fill="#A8683E" />
      {span(8).map((i) => <path key={i} d={`M${93 + i * 14.600} 149v-7q5-7 11 0v7Z`} fill={i > 4 ? "#A8683E" : "#D9A06A"} />)}
      {[84, 194].map((x) => (
        <g key={x}>
          <Tier x={x + 12} top={26} foot={34} y={134} h={56} lit="#F4C98C" shade="#A8683E" />
          {span(3).map((i) => <path key={i} d={`M${x - 1 + i * 9.500} 135v-7q3.500-6 7 0v7Z`} fill="#F4C98C" />)}
        </g>
      ))}
      <path d="M139 190v-22q2-11 11-15q9 4 11 15v22Z" fill="#47203A" />
      <path d="M150 143V62" stroke="#5A2F20" strokeWidth="4" strokeLinecap="round" />
      <path d="M152 64q26-8 58 6l-22 9 14 13q-28-4-50 4Z" fill="#F77F00" />
      <path d="M150 192l-14 26 26 20-34 28 30 24-30 40h40l18-38-28-26 32-30-28-20 10-24Z" fill="#F4C98C" opacity="0.8" />
      <path d="M0 326q70-22 150-4t150-4v82H0Z" fill={h.mid} />
      <path d="M0 356q90-20 170 0t130-6v50H0Z" fill={h.near} />
    </>
  ),
  // Rang Ghar, its roof an upturned boat, by the Brahmaputra.
  "ahom-kingdom": (h) => (
    <>
      <path d="M52 182q24-56 98-56t98 56q-98-20-196 0Z" fill="#E8785A" />
      <path d="M176 128q52 8 72 54q-34-8-60-10q4-26-12-44Z" fill="#AE4247" />
      {span(7).map((i) => <path key={i} d={`M${150 + (i - 3) * 12} 127Q${150 + (i - 3) * 22} 146 ${150 + (i - 3) * 26} 175`} fill="none" stroke="#FFD49A" strokeWidth="1.500" opacity="0.7" />)}
      <path d="M46 186q-14-12-6-24q8 14 22 16ZM254 186q14-12 6-24q-8 14-22 16Z" fill="#FFD49A" />
      <path d="M150 128v-18M138 118q12-14 24 0Z" stroke="#E0A800" strokeWidth="3" fill="#E0A800" strokeLinecap="round" />
      <path d="M62 180q88-16 176 0v66H62Z" fill="#F09A7A" />
      <path d="M180 174q30 1 58 6v66h-58Z" fill="#BC5A56" />
      {span(5).map((i) => <path key={i} d={`M${76 + i * 32} 240v-34q2-12 10-16q8 4 10 16v34Z`} fill="#5A2340" />)}
      <path d="M50 246h200v8H50Z" fill="#FFD49A" />
      <path d="M50 254h200v70H50Z" fill="#E8785A" />
      <path d="M186 254h64v70h-64Z" fill="#AE4247" />
      {span(5).map((i) => <path key={i} d={`M${66 + i * 36} 324v-42q2-14 12-19q10 5 12 19v42Z`} fill="#47203A" />)}
      <path d="M36 324h228v11H36Z" fill="#FFD49A" />
      {waves(344, h.water[0], 0)}
      {waves(368, h.water[1], 18)}
      <path d="M54 362q56 18 150 0q-14 20-40 20H92q-26 0-38-20Z" fill={h.near} />
    </>
  ),
  // A foreign ship comes in to Muziris through the palms.
  "chera-dynasty": (h) => (
    <>
      <path d="M0 292h300v108H0Z" fill={h.water[0]} />
      <path d="M150 288V122" stroke="#5A2F20" strokeWidth="6" strokeLinecap="round" />
      <path d="M96 142h108q14 54 0 104H96q12-52 0-104Z" fill="#FFF0D2" />
      <path d="M172 142h32q14 54 0 104h-32q14-52 0-104Z" fill="#E2B98E" />
      <path d="M103 176h105M104 210h105" stroke="#65A30D" strokeWidth="9" />
      <path d="M90 142h120M150 122l-66 150M150 122l74 150" stroke="#5A2F20" strokeWidth="2.500" strokeLinecap="round" />
      <path d="M151 122l24 7-24 7Z" fill="#E8542F" />
      <path d="M58 268q8 0 14 10h152q22-2 34-26q8 48-34 64H96q-32-8-38-48Z" fill="#A8583A" />
      <path d="M200 278h24q22-2 34-26q8 48-34 64h-44q22-14 20-38Z" fill="#74344A" />
      <path d="M66 290h180" stroke="#FFD49A" strokeWidth="4" />
      {waves(312, h.water[1], 0)}
      {waves(334, "#FFFFFF33", 16)}
      {palm(26, 400, 206, h.near)}
      {palm(58, 400, 150, h.near)}
      {palm(284, 400, 172, h.near, -1)}
      <path d="M0 400v-24q40-20 104-2t196-8v34Z" fill={h.near} />
    </>
  ),
  // The banded tower at Delhi and the broken arch beside it.
  "delhi-sultanate": (h) => (
    <>
      <path d="M182 330V232h16v-20h66v20h22v98h-22v-46q-2-30-32-44q-28 14-30 44v46Z" fill="#C46A52" />
      <path d="M250 330v-98h36v98h-22v-46q-1-14-14-26Z" fill="#8E3F4C" />
      {[[286, 58, 66, 46], [222, 48, 56, 60], [170, 39, 46, 48], [128, 31, 37, 38], [94, 23, 29, 30]].map(([y, top, foot, hh], i) => {
        const pale = i > 2;
        return (
          <g key={y}>
            <Tier x={112} top={top} foot={foot} y={y} h={hh + 6} lit={pale ? "#FFE6C4" : "#F0906A"} shade={pale ? "#D3A585" : "#B0504C"} />
            {[-0.3, -0.12, 0.06].map((k) => <path key={k} d={`M${112 + top * k} ${y + 4}L${112 + foot * k} ${y + hh}`} stroke={pale ? "#D3A585" : "#C8644E"} strokeWidth="2" />)}
            <path d={`M${112 - top * 0.64} ${y}h${top * 1.280}l-5 9h${-top * 1.280 + 10}Z`} fill="#FFD49A" />
          </g>
        );
      })}
      <Dome x={112} y={94} r={11} lit="#FFE6C4" shade="#D3A585" tall={1.2} />
      <path d="M104 336v-22q8-10 16 0v22Z" fill="#47203A" />
      <path d="M0 330q150-10 300 0v70H0Z" fill={h.near} />
      <path d="M90 332h46l20 68H62Z" fill="#F0906A" opacity="0.6" />
    </>
  ),
  // A painted gateway tower at Madurai over its lotus tank.
  "pandya-dynasty": (h) => {
    const paint = ["#1D8FE1", "#E8542F", "#22A447", "#E11D74", "#F2B21B"];
    return (
      <>
        {span(9).map((i) => {
          const w = 148 - i * 10.5;
          const y = 246 - i * 19;
          return (
            <g key={i}>
              <Tier top={w - 9} foot={w - 4} y={y} h={19} lit="#FFE1AC" shade="#D69870" />
              <Tier top={w - 4} foot={w} y={y + 14} h={5} lit={paint[i % 5]} shade={paint[(i + 2) % 5]} />
              {span(7).map((k) => <circle key={k} cx={150 + ((k + 0.5) / 7 - 0.5) * (w - 16)} cy={y + 8} r={3.600} fill={paint[(k + i) % 5]} />)}
            </g>
          );
        })}
        <path d="M118 94q-7-20 12-22h40q19 2 12 22Z" fill="#F2B21B" />
        <path d="M164 72h6q19 2 12 22h-18Z" fill="#C97A12" />
        {span(5).map((i) => <path key={i} d={`M${130 + i * 10} 72v-9`} stroke="#FFF0C2" strokeWidth="3.500" strokeLinecap="round" />)}
        <Tier top={154} foot={158} y={265} h={58} lit="#F0C08A" shade="#C07F62" />
        <path d="M132 323v-44h36v44Z" fill="#47203A" />
        <path d="M0 323h300v77H0Z" fill={h.water[1]} />
        {[0, 1, 2].map((i) => <path key={i} d={`M${30 - i * 15} ${323 + i * 7}h${240 + i * 30}v7H${30 - i * 15}Z`} fill={i % 2 ? "#D69870" : "#FFE1AC"} />)}
        {[[60, 366, 1], [150, 378, 1.3], [238, 364, 1]].map(([x, y, s]) => (
          <g key={x} transform={`translate(${x} ${y}) scale(${s})`}>
            <ellipse cx="0" cy="5" rx="25" ry="6" fill="#22A447" />
            <path d="M0 5q-20-3-17-14q10 2 17 14q7-12 17-14q3 11-17 14Z" fill="#F58AB4" />
            <path d="M0 5q-11-9 0-23q11 14 0 23Z" fill="#FFD0E2" />
          </g>
        ))}
      </>
    );
  },
  // The tower of victory at Chittor above the long wall.
  "rajput-mewar": (h) => (
    <>
      <path d="M0 330v-58q52-22 104-6h92q54-18 104 8v56Z" fill={h.near} />
      {span(9).map((i) => {
        const w = i === 8 ? 62 : 50 + ((i * 5) % 3) * 4;
        const y = 262 - i * 20;
        return (
          <g key={i}>
            <Tier top={w} foot={w} y={y} h={20} lit="#FFD49A" shade="#C47F5C" />
            <Tier top={w + 12} foot={w + 8} y={y} h={5} lit="#FFF0D2" shade="#DBA57C" />
            {[-1, 0, 1].map((k) => <path key={k} d={`M${147 + k * 15} ${y + 18}v-7q3-5 6 0v7Z`} fill="#7A3040" />)}
          </g>
        );
      })}
      <Dome x={150} y={102} r={24} lit="#FFF0D2" shade="#DBA57C" />
      <path d="M150 78V64" stroke="#DC2640" strokeWidth="4" strokeLinecap="round" />
      <Tier top={92} foot={104} y={282} h={28} lit="#FFD49A" shade="#C47F5C" />
      <path d="M0 308h300v52H0Z" fill="#D98A5C" />
      <path d="M0 308h300v7H0Z" fill="#FFD49A" />
      {span(15).map((i) => <path key={i} d={`M${i * 21 - 3} 309v-10q8-11 15 0v10Z`} fill="#FFD49A" />)}
      {[46, 254].map((x) => <path key={x} d={`M${x - 28} 362q0-54 6-70h44q6 16 6 70Z`} fill="#F0A872" />)}
      {[46, 254].map((x) => <path key={x} d={`M${x + 6} 292h16q6 16 6 70h-16q2-44-6-70Z`} fill="#B8664C" />)}
      <path d="M0 356q150-14 300 0v44H0Z" fill={h.near} />
    </>
  ),
  // Kailasa at Ellora, cut downwards out of the living cliff.
  "rashtrakuta-empire": (h) => (
    <>
      <path d="M0 126q60-20 150-14t150 10v278H0Z" fill="#8E4A5A" />
      <path d="M46 400V170q8-18 34-18h140q26 0 34 18v230Z" fill="#4A2342" />
      <path d="M0 126q60-20 150-14t150 10v16q-70-14-150-12T0 146Z" fill={h.near} />
      {[[8, 182], [12, 226], [6, 274], [262, 196], [268, 246], [258, 296]].map(([x, y]) => <path key={`${x}`} d={`M${x} ${y}h26`} stroke="#B56C6E" strokeWidth="5" strokeLinecap="round" />)}
      {span(4).map((i) => (
        <g key={i}>
          <Tier top={96 - i * 21} foot={104 - i * 21} y={236 - i * 20} h={20} lit="#F6C79A" shade="#B87466" />
          {span(4 - i).map((k, _, all) => <Dome key={k} x={150 + ((k + 0.5) / all.length - 0.5) * (88 - i * 21)} y={252 - i * 20} r={7} lit="#FFE3BE" shade="#D39A7C" />)}
        </g>
      ))}
      <Dome x={150} y={176} r={18} lit="#FFE3BE" shade="#D39A7C" />
      <path d="M150 158v-11" stroke="#E0A800" strokeWidth="4" strokeLinecap="round" />
      <path d="M84 256h132v8H84Z" fill="#FFE3BE" />
      <path d="M90 264h120v44H90Z" fill="#6A3450" />
      {span(5).map((i) => <path key={i} d={`M${92 + i * 26} 264h12v44h-12Z`} fill={i > 2 ? "#B87466" : "#F6C79A"} />)}
      <Tier top={140} foot={150} y={308} h={30} lit="#F6C79A" shade="#B87466" />
      {/* Elephants carry the temple. */}
      {span(4).map((i) => (
        <path key={i} transform={`translate(${84 + i * 36} 0)`} d="M2 366v-16q0-12 13-12q13 0 13 11q0 7-4 9q1 8-4 8q3-4 0-10h-2v10h-5v-8h-5v8Z" fill={i > 1 ? "#B87466" : "#FFE3BE"} />
      ))}
      {[62, 226].map((x) => (
        <g key={x}>
          <Tier x={x + 6} top={10} foot={14} y={214} h={152} lit="#F6C79A" shade="#B87466" />
          <path d={`M${x - 3} 214h18v-7h-18Z`} fill="#FFE3BE" />
        </g>
      ))}
      <path d="M46 366h208v34H46Z" fill="#C98A74" />
    </>
  ),
};

/** A small, stable number from a story's id. */
function seedOf(text: string): number {
  let n = 7;
  for (const ch of text) n = (n * 31 + ch.charCodeAt(0)) >>> 0;
  return n;
}

export function EmpirePlate({ empireId, seed: key = empireId, className }: { empireId: string; /** A story id, or nothing for the empire's own hour. */ seed?: string; className?: string }) {
  const seed = seedOf(key);
  const id = useId();
  // The empire's own plate keeps to the bright hours.
  const hour = HOURS[seed % (key === empireId ? 3 : 4)];
  const flip = (seed >>> 5) % 2 === 1;
  const scene = SCENES[empireId];
  const sunX = 58 + ((seed >>> 7) % 40);
  const sky = `plate-sky-${id}`;
  const cast = `plate-cast-${id}`;
  return (
    <svg viewBox="0 0 300 400" preserveAspectRatio="xMidYMid slice" className={cn("absolute inset-0 size-full", className)} aria-hidden>
      <linearGradient id={sky} x1="0" y1="0" x2="0" y2="0.8">
        <stop offset="0" stopColor={hour.sky[0]} />
        <stop offset="1" stopColor={hour.sky[1]} />
      </linearGradient>
      <linearGradient id={cast} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#fff" stopOpacity="0" />
        <stop offset="0.4" stopColor="#fff" />
      </linearGradient>
      <mask id={`${cast}-m`}>
        <rect y="90" width="300" height="310" fill={`url(#${cast})`} />
      </mask>
      <rect width="300" height="400" fill={`url(#${sky})`} />
      <g transform={flip ? "translate(300 0) scale(-1 1)" : undefined}>
        {hour.stars
          ? span(26).map((i) => (
              <circle key={i} cx={(i * 83 + seed) % 300} cy={(i * 47 + (seed >>> 3)) % 210} r={i % 5 ? 1.1 : 2} fill="#FFF6DC" opacity={i % 3 ? 0.6 : 1} />
            ))
          : null}
        <circle cx={sunX} cy={78} r={42} fill={hour.sun} opacity="0.22" />
        <circle cx={sunX} cy={78} r={25} fill={hour.sun} />
        <path d="M0 282q48-46 104-26t96-20 100 22v142H0Z" fill={hour.far} />
        <path d="M0 312q62-34 134-14t166-22v124H0Z" fill={hour.mid} />
        {scene ? scene(hour) : null}
        {/* From below the sun down, so the sun itself keeps its full light. */}
        <rect width="300" height="400" fill={hour.cast} mask={`url(#${cast}-m)`} />
      </g>
      {scene ? null : (
        <svg x="90" y="170" width="120" height="120" viewBox="0 0 32 32" color="#FFF6E5">
          <EmpireEmblem id={empireId} />
        </svg>
      )}
    </svg>
  );
}
