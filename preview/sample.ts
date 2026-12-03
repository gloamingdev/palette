// TypeScript preview for gloaming.
import { readFile } from "node:fs/promises";

export interface Shape {
  area(): number;
}

export enum Kind {
  Circle = "circle",
  Square = "square",
}

type Id<T> = T & { readonly id: number };

@sealed
class Circle implements Shape {
  static readonly PI = 3.14159;
  constructor(private radius: number) {}

  area(): number {
    return Circle.PI * this.radius ** 2;
  }
}

function sealed(target: Function): void {
  Object.seal(target);
}

export async function load<T>(path: string): Promise<Id<T>[]> {
  const text = await readFile(path, "utf8");
  if (!text || text.length === 0) {
    throw new Error(`empty file: ${path}`);
  }
  return JSON.parse(text) as Id<T>[];
}

const shapes: Shape[] = [new Circle(2)];
let total = 0;
for (const s of shapes) total += s.area();
console.log(Kind.Circle, total, /ab+c/gi.test("abbc"), null ?? undefined);
