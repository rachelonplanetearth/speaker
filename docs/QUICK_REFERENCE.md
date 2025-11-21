# Quick Reference: Feature Development Process

## The 4 Steps

### Step 1: Solution Assessment (Optional)
**When**: Multiple approaches, complex trade-offs
**File**: `docs/plans/{feature}_step1_solution_assessment.md`
**Content**: Problem, 2-4 options with pros/cons, recommendation
**Size**: ≤1 page

### Step 2: Feature Description
**File**: `docs/plans/{feature}_step2_feature_description.md`
**Content**: Problem, user stories, requirements, user flow, success criteria
**Size**: ≤1 page

### Step 3: Development Plan
**File**: `docs/plans/{feature}_step3_development_plan.md`
**Content**: Atomic stages (≤1 hour each), dependencies, verification, risks
**Size**: ≤1 page

### Step 4: Implementation
**File**: `docs/plans/{feature}_step4_implementation_summary.md`
**Process**: 
1. Create feature branch: `feature/{feature-name}`
2. Commit planning docs (Steps 1-3)
3. Implement stages one at a time
4. Update summary after each stage
5. Manual smoke testing is sufficient

## Workflow

```
Simple Feature:
  Step 2 → Step 3 → Step 4

Complex Feature:
  Step 1 → Step 2 → Step 3 → Step 4
```

## Key Rules

✅ **DO**:
- Get explicit approval ("Approved Step N") before proceeding
- Create feature branch before Step 4
- Keep stages small (≤1 hour, ≤50 lines)
- Commit planning docs before implementation
- Update implementation summary as you go

❌ **DON'T**:
- Skip planning steps
- Create next step's doc without approval
- Make stages >2 hours
- Change requirements mid-implementation
- Write >1 page per planning document

## Approval Process

After each step, wait for user to say: **"Approved Step N"**

Only then proceed to the next step.

## File Locations

- Planning docs: `docs/plans/`
- Architecture: `docs/ARCHITECTURE.md`
- Development guide: `docs/DEVELOPMENT.md`
- Process details: `FEATURE_DEVELOPMENT_PROCESS.md`

