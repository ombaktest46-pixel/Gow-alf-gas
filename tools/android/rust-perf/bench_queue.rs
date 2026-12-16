// Standalone scheduler experiment. No game callbacks cross the language boundary.
use std::{collections::VecDeque, sync::{Arc,Condvar,Mutex, atomic::{AtomicUsize,Ordering}},thread, time::Instant};
#[derive(Default)]
struct Jobs {
    ready: [VecDeque<Instant>;2],
    closed: bool,
}
fn main(){
    for _ in 0..5 {
        let shared=Arc::new((Mutex::new(Jobs { ready: [VecDeque::with_capacity(64), VecDeque::with_capacity(64)], closed:false }),Condvar::new()));
        let done=Arc::new(AtomicUsize::new(0));
        let wait=Arc::new(AtomicUsize::new(0));
        let mut workers=Vec::new();
        for _ in 0..2 {
            let shared=shared.clone();
            let done=done.clone();
            let wait=wait.clone();
            workers.push(thread::spawn(move || loop {
                let (m,cv)=&*shared;
                let mut jobs=m.lock().unwrap();
                while !jobs.closed && jobs.ready.iter().all(|q|q.is_empty()){
                    jobs=cv.wait(jobs).unwrap();
                }
                let Some(t)=jobs.ready[0].pop_front().or_else(|| jobs.ready[1].pop_front()) else {return};
                wait.fetch_add(t.elapsed().as_nanos() as usize,Ordering::SeqCst);
                drop(jobs);
                done.fetch_add(1,Ordering::Relaxed);
            }));
        }
        let start=Instant::now();
        let (m,cv)=&*shared;
        for i in 0..20000 {
            loop {
                let mut jobs=m.lock().unwrap();
                if jobs.ready[0].len()+jobs.ready[1].len()<64 {
                    jobs.ready[usize::from(i%8!=0)].push_back(Instant::now());
                    drop(jobs);
                    cv.notify_one();
                    break;
                }
                drop(jobs);
                thread::yield_now();
            }
        }
        m.lock().unwrap().closed=true;
        cv.notify_all();
        for w in workers { w.join().unwrap(); }
        assert_eq!(done.load(Ordering::Relaxed),20000);
        println!("queue {:.1} ns/job",start.elapsed().as_nanos() as f64/20000.);
    }
}
