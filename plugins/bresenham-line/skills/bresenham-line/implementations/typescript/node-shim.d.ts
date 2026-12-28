// Minimal typing for the one Node API the test driver uses, so no @types/node install is needed.
declare module "node:fs" {
  export function readFileSync(fd: number, encoding: "utf8"): string;
}
