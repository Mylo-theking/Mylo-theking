(define (leaf-calculate input)
  (if (string=? (string-strip-spaces input) "") 
      "" 
      (with-exception-handler
        (lambda (e) "...") 
        (lambda ()
          (let ((clean (string-strip-spaces input)))
            (cond 
             
              ((string-contains clean "log(")
               (let* ((inner (extract-between clean "(" ")"))
                      (parts (string-split inner #\,)))
                 (let ((val (string->number (car parts)))
                       (base (if (> (length parts) 1) (string->number (cadr parts)) 10)))
                   (object->string (/ (log val) (log base))))))
              
              
              ((find-operator clean) => 
               (lambda (op-data)
                 (let ((op (car op-data))
                       (pos (cdr op-data)))
                   (let ((a (string->number (substring clean 0 pos)))
                         (b (string->number (substring clean (+ pos (string-length op)) (string-length clean)))))
                     (object->string
                      (cond ((string=? op "+") (+ a b))
                            ((string=? op "-") (- a b))
                            ((string=? op "*") (* a b))
                            ((string=? op "/") (if (= b 0) "div by zero" (/ a b)))
                            ((string=? op "^") (expt a b))
                            ((string=? op "mod") (modulo (inexact->exact a) (inexact->exact b)))
                            (else "NaN")))))))
              
              
              (else (object->string (eval (read (open-input-string input)))))))))))



(define (string-strip-spaces str)
  (list->string (filter (lambda (c) (not (char-whitespace? c))) (string->list str))))

(define (extract-between str start-char end-char)
  (let ((s (+ (string-contains str start-char) 1))
        (e (string-contains str end-char)))
    (if (and s e) (substring str s e) "")))

(define (find-operator str)
  (let loop ((ops '("^" "*" "/" "+" "-" "mod")))
    (if (null? ops) #f
        (let ((pos (string-contains str (car ops))))
          (if pos (cons (car ops) pos) (loop (cdr ops)))))))

(define (string-split str ch)
  (let loop ((start 0) (res '()))
    (let ((p (string-index str ch start)))
      (if p
          (loop (+ p 1) (cons (substring str start p) res))
          (reverse (cons (substring str start (string-length str)) res))))))

(define (string-index str ch start)
  (let loop ((i start))
    (cond ((>= i (string-length str)) #f)
          ((char=? (string-ref str i) ch) i)
          (else (loop (+ i 1))))))



(define (start-leaf)
  (let ((tk (open-process '(path: "wish"))))
    
   
    (define (send cmd)
      (display cmd tk) (newline tk) (force-output tk))

    
    (define (update-display val)
      (send (string-append ".res configure -text \"" val "\"")))

    
    (send "wm title . \"Leaf (qalc mode)\"")
    (send ". configure -bg #1e1e1e")
    (send "wm geometry . 500x200")

    
    (send "label .res -text \"0\" -bg #1e1e1e -fg #ffffff -font {Consolas 24 bold} -pady 20")
    (send "pack .res -fill x")

    
    (send "label .eq -textvariable c -bg #1e1e1e -fg #888888 -font {Consolas 12}")
    (send "pack .eq -fill x")

   
    (send "frame .f -bg #333333")
    (send "pack .f -fill x -side bottom")
    (send "entry .e -textvariable c -bg #252526 -fg #4ec9b0 -insertbackground white -font {Consolas 14} -borderwidth 0 -justify center")
    (send "pack .e -fill x -ipady 10")
    (send "focus .e")

    
    (send "bind .e <KeyRelease> { puts $c }")

   
    (let main-loop ()
      (let ((raw (read-line tk)))
        (if (not (eof-object? raw))
            (begin
              (let ((result (leaf-calculate raw)))
                (update-display result)
                (main-loop)))))
      (close-port tk))))

(start-leaf)
