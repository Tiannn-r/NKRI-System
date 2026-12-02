@if(app()->environment('staging'))
@php($prodUrl = config('environments.production_url'))
<div class="no-print w-full bg-amber-500 text-slate-950 border-b border-amber-600 px-3 sm:px-6 py-1.5 text-xs font-bold flex flex-wrap items-center justify-between gap-2 z-50">
  <div class="flex items-center gap-2">
    <i class="fa-solid fa-flask"></i>
    <span>MODE STAGING — DATA UJI COBA</span>
  </div>
  @if(!empty($prodUrl))
  <a href="{{ $prodUrl }}"
    class="inline-flex items-center gap-1.5 bg-slate-950 hover:bg-slate-800 text-amber-300 px-2.5 py-0.5 rounded-md text-[11px] font-bold transition no-underline">
    <i class="fa-solid fa-arrow-up-right-from-square text-[10px]"></i>
    <span>Ke Production</span>
  </a>
  @endif
</div>
@endif
