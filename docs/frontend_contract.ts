/** 신규 독립 프론트용 계약. 현재 HTTP API가 존재한다는 뜻이 아님. */
export type Level = 'beginner' | 'intermediate' | 'expert';
export type Feature = 'find' | 'detail' | 'compare' | 'legacy-edit' | 'recommend' | 'my-routine';
export type BodyGroup = '전체' | '상체' | '하체' | '어깨' | '등' | '가슴' | '팔' | '복부';
export type Target = {kind:'group';value:BodyGroup} | {kind:'muscle';value:string};
export type ErrorCode = 'KEY_MISSING' | 'INDEX_MISSING' | 'INDEX_MISMATCH' | 'DATA_MISSING'
  | 'SOURCE_FETCH_FAILED' | 'GENERATION_FAILED' | 'TRANSLATION_FAILED' | 'INVALID_INPUT'
  | 'STALE_ROUTINE' | 'NETWORK_ERROR' | 'NOT_FOUND';
export interface DomainError { code:ErrorCode; message:string; retryable:boolean; field?:string; }
export type Result<T> = {ok:true;data:T} | {ok:false;error:DomainError};
export interface RequestContext {requestId:string;signal?:AbortSignal;}

export interface Exercise {
  id:string; nameEn:string; nameKo:string; aliases:string[]; level:Level;
  equipment:string|null; requiredEquipment:string[];
  primaryMuscles:string[]; secondaryMuscles:string[];
  force:string|null; mechanic:string|null;
  instructionStepsEn:string[]; imageUrls:string[]; sourceUrl:string;
}
export interface Catalog {
  exercises:Exercise[]; total:number; equipmentLabels:Record<string,string>;
  muscleLabels:Record<string,string>; bodyGroups:Record<BodyGroup,string[]>;
}
export interface Health {
  dataAvailable:boolean; indexAvailable:boolean; indexMatchesData:boolean;
  aiAvailable:boolean; metadataCount:number; documentChunkCount:number;
}
export interface Conditions {
  /** unrestricted는 검색에서 장비를 비우면 제한 없음이라는 의미. */
  availabilityMode:'unrestricted'|'specified';
  availableEquipment:string[]; excludedEquipment:string[];
  levels:Level[]; muscles:string[]; needsClarification:boolean; difficultyNote:string;
}
export interface SearchRequest {query:string;conditions:Conditions;limit:number;}
export interface SearchResult {exerciseIds:string[];totalMatches:number;appliedConditions:Conditions;}
export interface Translation {exerciseId:string;stepsKo:string[];sourceVersion:string;cached:boolean;}
export interface Evidence {
  citationNumber:number;sourceId:string;exerciseId:string;
  kind:'항목 메타데이터'|'운동 설명 원문'|'공식 구성 원칙'|'논문 원문';
  title:string;sourceUrl:string;text:string;
}
export interface ChatMessage {
  messageId:string;role:'user'|'assistant';content:string;exerciseId:string;
  evidence?:Evidence[];
}
export type AnswerTask = 'exercise-question'|'comparison'|'routine-principles'|'swap-comparison';
export interface AnswerRequest {
  exerciseIds:string[];question:string;history:ChatMessage[];
  mode:'ai'|'original';task:AnswerTask;
  /** 규칙 설명이 필요하면 자유문에 숨기지 말고 어댑터에 별도로 전달. */
  swapRoles?:{originalId:string;candidateId:string};
}
export interface Answer {
  content:string;evidence:Evidence[];mode:'ai'|'original';
  answerModel:string|null;warnings:string[];
}
export interface RoutineRow {
  rowId:string;exerciseId:string;sets:number;reps:number;
  reason?:string;previousExerciseId?:string;
}
export interface RoutineConstraints {
  availableEquipment:string[];level?:Level;target?:Target;resolvedMuscles:string[];
}
export interface RoutineSnapshot {
  routineId:string;version:number;rows:RoutineRow[];constraints?:RoutineConstraints;
}
export interface ParsedRow {exerciseId:string;sets:number|null;reps:number|null;}
export interface ParsedRoutine {rows:ParsedRow[];unknownLines:string[];}
export interface RecommendationRequest {
  availableEquipment:string[];level:Level;target:Target;count:number;sets:number;reps:number;
}
export interface Recommendation {routine:RoutineSnapshot;missingMuscles:string[];warnings:string[];}
export interface TimeAssumptions {secondsPerRep:number;restSeconds:number;transitionSeconds:number;}
export interface MuscleDistribution {muscle:string;exerciseCount:number;setCount:number;}
export interface RoutineSummary {
  routineVersion:number;totalSets:number|null;minutes:number|null;assumptions:TimeAssumptions;
  distribution:MuscleDistribution[];missingMuscles:string[];warnings:string[];
}
export interface LegacyEdit {
  rowIndex:number;exerciseId:string;status:'keep'|'review';missingEquipment:string[];
  candidateIds:string[];ruleIds:string[];
}
export interface AlternativesRequest {
  routine:RoutineSnapshot;rowId:string;availableEquipment:string[];
  /** 추천 교체는 생성 당시 난도를 전달, 내 루틴은 원래 운동 난도 사용. */
  level?:Level;resolvedMuscles:string[];
}
export interface Alternatives {
  routineVersion:number;rowId:string;originalExerciseId:string;candidateIds:string[];ruleIds:string[];
}
export interface SwapRequest extends AlternativesRequest {
  expectedVersion:number;expectedExerciseId:string;candidateExerciseId:string;
}

/** URL이나 API 키를 고정하지 않고 구현체를 교체하는 서비스 경계. */
export interface HealthStudioService {
  getHealth(ctx:RequestContext):Promise<Result<Health>>;
  getCatalog(ctx:RequestContext):Promise<Result<Catalog>>;
  resolveConditions(query:string,ctx:RequestContext):Promise<Result<Conditions>>;
  search(input:SearchRequest,ctx:RequestContext):Promise<Result<SearchResult>>;
  getExercise(id:string,ctx:RequestContext):Promise<Result<Exercise>>;
  translateInstructions(id:string,ctx:RequestContext):Promise<Result<Translation>>;
  answer(input:AnswerRequest,ctx:RequestContext):Promise<Result<Answer>>;
  parseRoutine(text:string,ctx:RequestContext):Promise<Result<ParsedRoutine>>;
  recommend(input:RecommendationRequest,ctx:RequestContext):Promise<Result<Recommendation>>;
  inspectLegacyEdits(rows:ParsedRow[],availableEquipment:string[],ctx:RequestContext):Promise<Result<LegacyEdit[]>>;
  getAlternatives(input:AlternativesRequest,ctx:RequestContext):Promise<Result<Alternatives>>;
  applySwap(input:SwapRequest,ctx:RequestContext):Promise<Result<RoutineSnapshot>>;
  summarize(routine:RoutineSnapshot,assumptions:TimeAssumptions,ctx:RequestContext):Promise<Result<RoutineSummary>>;
}
