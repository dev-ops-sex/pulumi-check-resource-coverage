/**
 * UI components for resource coverage visualization
 */

import { ResourceCoverage } from '@pulumi-coverage/core';

export interface CoverageDisplayProps {
  coverage: ResourceCoverage;
}

export function formatCoveragePercentage(percentage: number): string {
  return `${percentage.toFixed(2)}%`;
}

export function getCoverageStatus(percentage: number): 'low' | 'medium' | 'high' {
  if (percentage < 30) return 'low';
  if (percentage < 70) return 'medium';
  return 'high';
}

export function renderCoverageReport(coverage: ResourceCoverage): string {
  const status = getCoverageStatus(coverage.coveragePercentage);
  return `Provider: ${coverage.provider}
Coverage: ${formatCoveragePercentage(coverage.coveragePercentage)} (${coverage.coveredResources}/${coverage.totalResources})
Status: ${status}`;
}
