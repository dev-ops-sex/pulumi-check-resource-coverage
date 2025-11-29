/**
 * Core utilities for Pulumi resource coverage checking
 */

export interface ResourceCoverage {
  provider: string;
  totalResources: number;
  coveredResources: number;
  coveragePercentage: number;
}

export function calculateCoverage(total: number, covered: number): number {
  if (total === 0) return 0;
  return Math.round((covered / total) * 100 * 100) / 100;
}

export function createCoverageReport(
  provider: string,
  total: number,
  covered: number
): ResourceCoverage {
  return {
    provider,
    totalResources: total,
    coveredResources: covered,
    coveragePercentage: calculateCoverage(total, covered),
  };
}
