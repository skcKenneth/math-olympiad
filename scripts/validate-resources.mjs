import { validateReleaseDirectory } from './teaching-resource-policy.mjs';
import {resolve} from "node:path";
await validateReleaseDirectory(resolve("public/resources/macau-school-math-competition-2019-2026"),{allowManagedReceipt:true});
console.log("Resource manifest verified");
