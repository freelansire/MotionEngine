"""Audit generated frame metadata and decoded video timing. Not a general vision model."""
import argparse,json,subprocess
from pathlib import Path
from fractions import Fraction

def audit(video):
    video=Path(video);meta=json.loads(Path(str(video)+'.frames.json').read_text());w,h,fps=meta['width'],meta['height'],meta['fps'];frames=meta['frames']
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=width,height,avg_frame_rate,codec_name,duration:frame=best_effort_timestamp_time','-of','json',str(video)]));s=probe['streams'][0];times=[float(f['best_effort_timestamp_time']) for f in probe['frames'] if 'best_effort_timestamp_time' in f];margin=(w*.05,h*.05)
    unsafe=[];clipped=[];longest=run=0;end_frames=0
    for f in frames:
        boxes=f['critical_bounds'];bad=any(x0<margin[0] or y0<margin[1] or x1>w-margin[0] or y1>h-margin[1] for x0,y0,x1,y1 in boxes)
        if bad:unsafe.append(f['frame'])
        if any(x0<0 or y0<0 or x1>w or y1>h for x0,y0,x1,y1 in boxes):clipped.append(f['frame'])
        if f['end_card']:end_frames+=1;run+=1;longest=max(run,longest)
        else:run=0
    intervals=[b-a for a,b in zip(times,times[1:])];bad_intervals=sum(abs(dt-1/fps)>0.0001 for dt in intervals)
    result={'file':video.name,'resolution':[s['width'],s['height']],'codec':s['codec_name'],'fps':float(Fraction(s['avg_frame_rate'])),'duration_seconds':float(s['duration']),'decoded_frames':len(times),'expected_frames':len(frames),'timestamp_interval_errors':bad_intervals,'critical_text_unsafe_frames':len(unsafe),'critical_text_clipped_frames':len(clipped),'total_end_card_seconds':round(end_frames/fps,3),'longest_continuous_end_card_seconds':round(longest/fps,3),'checks':{'resolution':(s['width'],s['height'])==(w,h),'frame_count':len(times)==len(frames),'frame_rate':float(Fraction(s['avg_frame_rate']))==fps,'constant_timing':bad_intervals==0,'critical_text_inside_5_percent_margins':not unsafe,'end_card_hold_at_least_3_seconds':longest/fps>=3}}
    result['pass']=all(result['checks'].values());return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('videos',nargs='+');p.add_argument('--out',default='audit_report.json');args=p.parse_args();results=[audit(v) for v in args.videos];Path(args.out).write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
