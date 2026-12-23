import type { Scene } from "@resana/ui/iso/engine";
import { bars, block, bubble, coins, keys, papers, person, scene, screen, tiles } from "@resana/ui/iso/kit";

/** Tajrobe's isometric scenes. Every section shows what is done there. */
export const scenes = {
  /** A mentor, their open times and the conversation that follows. */
  home: scene(
    [
      { id: "mentor", pin: [40, 44, 48], solids: [block([22, 24, 0], [46, 46, 8], { tone: "tint", r: 8 }), ...person([34, 36, 8], 1.1)] },
      { id: "times", pin: [150, 40, 112], solids: [...screen([92, 34, 0], 112, 108), ...keys([102, 43, 14], 4, 3, [20, 18], { on: [6], group: "time" })] },
      { id: "talk", pin: [70, 150, 74], float: 2.5, solids: bubble([34, 140, 8], 78, 62) },
      { id: "notes", pin: [165, 135, 16], solids: papers([138, 108, 0], 58, 66, 3) },
    ],
    [[[45, 74, 0], [45, 100, 0], [168, 100, 0], [168, 108, 0]], [[72, 136, 0], [72, 100, 0], [148, 100, 0], [148, 46, 0]]],
  ),
  /** The week, with the chosen hour raised. */
  sessions: scene(
    [
      { id: "week", pin: [70, 60, 14], solids: [block([20, 28, 0], [126, 116, 6], { r: 8, tone: "paper" }), ...tiles([28, 36, 6], 5, 5, [18, 16], { gap: 5, on: [7, 16] })] },
      { id: "join", pin: [180, 40, 88], solids: [...screen([158, 28, 0], 50, 78), ...person([171, 58, 0], 0.9)] },
      { id: "notes", pin: [180, 140, 14], solids: papers([156, 112, 0], 46, 56, 2, 3) },
    ],
    [[[146, 82, 0], [180, 82, 0], [180, 112, 0]]],
  ),
  /** A question goes one way, its answer comes back. */
  questions: scene(
    [
      { id: "ask", pin: [60, 60, 84], float: 2, solids: bubble([24, 52, 6], 84, 66, 2) },
      { id: "answer", pin: [156, 110, 74], float: 2, solids: bubble([118, 104, 6], 80, 60, 3, "tint") },
      { id: "people", pin: [40, 140, 36], solids: [...person([30, 128, 0]), ...person([172, 30, 0], 1, true)] },
    ],
    [[[52, 139, 0], [110, 139, 0], [110, 41, 0], [172, 41, 0]]],
  ),
  /** One table, many seats. */
  groups: scene(
    [
      { id: "table", pin: [108, 94, 26], solids: [block([66, 56, 0], [88, 78, 20], { round: true, tone: "tint" }), ...papers([92, 78, 20], 34, 36, 1, 1)] },
      { id: "seats", pin: [172, 100, 40], solids: [...person([30, 60, 0], 0.95, true), ...person([60, 22, 0], 0.95), ...person([126, 22, 0], 0.95, true), ...person([172, 60, 0], 0.95), ...person([172, 118, 0], 0.95, true), ...person([126, 148, 0], 0.95), ...person([60, 148, 0], 0.95), ...person([30, 112, 0], 0.95)] },
    ],
  ),
  /** What a mentor sets up: services, hours and what comes in. */
  mentor: scene(
    [
      { id: "services", pin: [60, 40, 104], solids: [...screen([22, 32, 0], 84, 100, 0), ...keys([32, 41, 12], 1, 3, [64, 18], { gap: 6, on: [0] })] },
      { id: "hours", pin: [70, 130, 14], solids: [block([22, 88, 0], [96, 76, 6], { r: 8 }), ...tiles([30, 96, 6], 4, 3, [17, 16], { gap: 5, on: [1, 5, 6] })] },
      { id: "income", pin: [170, 60, 78], solids: [...bars([134, 34, 0], [22, 36, 48, 66]), ...coins([150, 110, 0], 5, 32)] },
    ],
    [[[70, 164, 0], [128, 164, 0], [128, 92, 0], [190, 92, 0]]],
  ),
} satisfies Record<string, Scene>;

export type SceneName = keyof typeof scenes;
