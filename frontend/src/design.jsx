import React from 'react';
export const DICTIONARIES = {
  levels: { beginner: '초급', intermediate: '중급', expert: '전문가급' },
  equipments: {
    dumbbell: '덤벨', barbell: '바벨', cable: '케이블', machine: '머신',
    'body only': '맨몸', kettlebells: '케틀벨', bands: '밴드', bench: '벤치',
    'pullup bar': '철봉', chair: '의자', 'exercise ball': '짐볼', 'bosu ball': '보수볼', box: '박스'
  },
  muscles: {
    abdominals: '복부', abductors: '허벅지 바깥쪽', adductors: '허벅지 안쪽',
    biceps: '이두근', calves: '종아리', chest: '가슴', forearms: '전완근',
    glutes: '둔근', hamstrings: '허벅지 뒤쪽', lats: '광배근',
    'lower back': '허리 아래쪽', 'middle back': '등 중앙', neck: '목',
    quadriceps: '허벅지 앞쪽', shoulders: '어깨', traps: '승모근', triceps: '삼두근'
  },
  bodyGroups: {
    '전체': [],
    '상체': ['chest', 'middle back', 'lats', 'lower back', 'shoulders', 'traps', 'biceps', 'triceps', 'forearms'],
    '하체': ['quadriceps', 'hamstrings', 'glutes', 'calves', 'adductors', 'abductors'],
    '어깨': ['shoulders', 'traps'],
    '등': ['middle back', 'lats', 'lower back'],
    '가슴': ['chest'],
    '팔': ['biceps', 'triceps', 'forearms'],
    '복부': ['abdominals']
  }
};

export function GymStudioLogo() {
  return (
    <div className="flex items-center gap-3">
      {/* Heavy-Duty Geometric Iron Barbell Emblem Logo */}
      <div className="relative w-10 h-10 bg-black border-2 border-lime-400 flex items-center justify-center shrink-0">
        <svg viewBox="0 0 100 100" className="w-7 h-7 text-lime-400 fill-current">
          {/* Left Plate Outer */}
          <rect x="12" y="20" width="12" height="60" />
          {/* Left Plate Inner */}
          <rect x="27" y="28" width="8" height="44" />
          {/* Center Bar */}
          <rect x="35" y="45" width="30" height="10" />
          {/* Right Plate Inner */}
          <rect x="65" y="28" width="8" height="44" />
          {/* Right Plate Outer */}
          <rect x="76" y="20" width="12" height="60" />
          {/* Knurling center indicator */}
          <line x1="50" y1="40" x2="50" y2="60" stroke="#000" strokeWidth="4" />
        </svg>
      </div>
      <div>
        <div className="flex items-center gap-1.5">
          <h1 className="text-xl font-black tracking-tighter text-white font-mono uppercase">
            HEAVY WORKOUT
          </h1>
          <span className="bg-lime-400 text-black text-[12px] font-black tracking-widest px-1 py-0.2 uppercase">
            PRO
          </span>
        </div>
        <p className="text-xs font-bold text-lime-400/90 tracking-widest uppercase font-mono">
          헬스 루틴 편집실
        </p>
      </div>
    </div>
  );
}

