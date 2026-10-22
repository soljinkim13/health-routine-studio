import React from 'react';
import {describe,it,expect,vi,beforeEach} from 'vitest';
import {render,screen,within,waitFor} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import fixture from '../../docs/frontend_fixtures.json';
import App from './App.jsx';
import {addUniqueRows} from './api.js';
const api=vi.hoisted(()=>Object.fromEntries(['getHealth','getCatalog','resolveConditions','search','translateInstructions','answer','parseRoutine','recommend','getAlternatives','applySwap','summarize'].map(k=>[k,vi.fn()])));
vi.mock('./api.js',async original=>({...await original(),service:api}));
const exercises=fixture.catalog.exercises;
async function start(){render(<App/>);await screen.findByText(/LIVE CATALOG 6/);}
async function navigate(name){await userEvent.click(within(screen.getByRole('navigation')).getByRole('button',{name}));}
beforeEach(()=>{
  vi.resetAllMocks();
  api.getCatalog.mockResolvedValue(exercises);
  api.getHealth.mockResolvedValue({status:'healthy',keyStatus:'active',metadataCount:506,documentChunkCount:234});
  api.summarize.mockImplementation(async rows=>({totalSets:rows.reduce((n,r)=>n+r.sets,0),estimatedMinutes:10,muscleDistribution:{'middle back':3},missingMuscles:[]}));
  api.resolveConditions.mockResolvedValue({parsedLevel:'beginner',parsedEquipments:['dumbbell','bench'],parsedMuscles:['middle back'],excluded:[],needsUserConfirmation:false,difficultyNote:'초급으로 해석'});
  api.search.mockResolvedValue({items:[exercises[0]],totalMatches:1});
  api.answer.mockResolvedValue({answerMarkdown:'실제 연결 형식 테스트 답변입니다. [근거 1]',citedSources:[{citationNumber:1,title:'테스트 운동 원문',sourceUrl:exercises[0].sourceUrl,kind:'운동 설명 원문',text:'입력 근거'}],mode:'ai',warnings:[]});
  api.getAlternatives.mockResolvedValue([]);
  api.recommend.mockResolvedValue({routineRows:[{rowId:'rec-a',exerciseId:exercises[0].id,sets:3,reps:10,reason:'조건 충족'},{rowId:'rec-b',exerciseId:exercises[2].id,sets:3,reps:10,reason:'조건 충족'}],generatedCriteria:{level:'beginner',bodyPart:'전체',equipments:['dumbbell','bench'],count:5},muscles:[],missingMuscles:[]});
});
describe('design connected flows',()=>{
  it('parses natural conditions and sends exact equipment and primary muscle search',async()=>{
    await start();await userEvent.click(screen.getByRole('button',{name:'PARSER & SEARCH'}));
    await screen.findByRole('button',{name:'담기 +'});
    expect(api.search).toHaveBeenCalledWith(expect.objectContaining({level:'beginner',equipments:['dumbbell','bench'],muscles:['middle back']}));
    await userEvent.click(screen.getAllByRole('button',{name:'상세·질문',exact:true}).at(-1));
  });
  it('keeps exercise history across navigation and shows actual evidence URLs',async()=>{
    await start();await navigate('상세·질문');
    await userEvent.type(screen.getByLabelText('운동 질문'),'어떤 장비가 필요해?');await userEvent.click(screen.getByRole('button',{name:'SEND'}));
    await screen.findByText(/실제 연결 형식 테스트 답변/);
    expect(api.answer.mock.calls[0][0]).toEqual([exercises[0].id]);
    await userEvent.click(screen.getByText('실제로 인용한 근거 1건'));
    expect(screen.getByRole('link',{name:/원문 보기/})).toHaveAttribute('href',exercises[0].sourceUrl);
    await navigate('운동 비교');await navigate('상세·질문');
    expect(screen.getByText('어떤 장비가 필요해?')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button',{name:'이 운동 대화 지우기'}));
    expect(screen.queryByText('어떤 장비가 필요해?')).not.toBeInTheDocument();
  });
  it('comparison passes the two real IDs instead of global',async()=>{
    await start();await navigate('운동 비교');
    await userEvent.click(screen.getByRole('button',{name:/차이점 분석/}));
    await screen.findByText(/실제 연결 형식 테스트 답변/);
    expect(api.answer.mock.calls[0][0]).toEqual([exercises[0].id,exercises[1].id]);
  });
  it('deduplicates imports and preserves editable sets and row order',async()=>{
    await start();await navigate('상세·질문');
    await userEvent.click(screen.getByRole('button',{name:'내 루틴에 담기'}));
    await navigate(/내 루틴/);
    const input=screen.getByLabelText(exercises[0].nameKo+' 세트 수');
    await userEvent.type(input,'4',{initialSelectionStart:0,initialSelectionEnd:input.value.length});
    await navigate('루틴 추천');await userEvent.click(screen.getByRole('button',{name:'GENERATE RECOMMENDATION'}));
    await screen.findByRole('button',{name:'전체 내 루틴에 담기'});
    await userEvent.click(screen.getByRole('button',{name:'전체 내 루틴에 담기'}));
    await navigate(/내 루틴/);
    expect(screen.getByLabelText(exercises[0].nameKo+' 세트 수')).toHaveValue(4);
    expect(screen.getByLabelText(exercises[2].nameKo+' 세트 수')).toHaveValue(3);
    await userEvent.click(screen.getByRole('button',{name:exercises[0].nameKo+' 아래로'}));
    expect(screen.getByRole('button',{name:exercises[0].nameKo+' 아래로'})).toBeDisabled();
    await userEvent.click(screen.getByRole('button',{name:exercises[2].nameKo+' 삭제'}));
    expect(screen.queryByLabelText(exercises[2].nameKo+' 세트 수')).not.toBeInTheDocument();
  });
  it('failure keeps the user message and does not fabricate an AI answer',async()=>{
    api.answer.mockRejectedValue(new Error('API 연결을 확인하세요.'));
    await start();await navigate('상세·질문');await userEvent.type(screen.getByLabelText('운동 질문'),'장비 설명');await userEvent.click(screen.getByRole('button',{name:'SEND'}));
    await screen.findByRole('alert');
    expect(screen.getByText('장비 설명')).toBeInTheDocument();
    expect(screen.queryByText(/실제 연결 형식 테스트 답변/)).not.toBeInTheDocument();
  });
  it('batch import never overwrites existing user input',()=>{
    const old=[{rowId:'x',exerciseId:'a',sets:4,reps:12}];
    const changed=addUniqueRows(old,[{exerciseId:'a',sets:3,reps:10},{exerciseId:'b',sets:3,reps:10}]);
    expect(changed).toHaveLength(2);expect(changed[0]).toEqual(old[0]);
  });
});
