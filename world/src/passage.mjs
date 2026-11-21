// Sections use metres. Distance increases from the willow to the shack.
export function sectionAt(sections, distance) {
  for (let i = 1; i < sections.length; i++) {
    const a = sections[i - 1];
    const b = sections[i];
    if (distance > b[0]) continue;
    const t = Math.max(0, (distance - a[0]) / (b[0] - a[0]));
    return [1, 2, 3].map(index => a[index] + (b[index] - a[index]) * t);
  }
  return sections.at(-1).slice(1);
}

export function inPassage(sections, x, z) {
  if (z > -.94 || -z > sections.at(-1)[0] - .94) return false;
  const [center, , radius] = sectionAt(sections, -z);
  return Math.abs(x - center) <= radius - .76;
}
