/**
 * Web application entry point
 */

import { createCoverageReport } from '@pulumi-coverage/core';
import { renderCoverageReport } from '@pulumi-coverage/ui';

// Example usage
const awsCoverage = createCoverageReport('AWS', 500, 425);
const azureCoverage = createCoverageReport('Azure', 300, 180);

console.log('=== Pulumi Resource Coverage Report ===\n');
console.log(renderCoverageReport(awsCoverage));
console.log('\n');
console.log(renderCoverageReport(azureCoverage));
