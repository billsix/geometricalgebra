;; -*- no-byte-compile: t; lexical-binding: nil -*-
(define-package "magit" "20270101.1841"
  "A Git porcelain inside Emacs."
  '((emacs         "29.1")
    (compat        "31.1")
    (cond-let      "1.1")
    (llama         "1.0")
    (magit-section "4.8")
    (transient     "0.14")
    (with-editor   "3.7"))
  :url "https://github.com/magit/magit"
  :commit "5cf8e7bdf0cbaaf792fa20ad010c9b2fad7a11a3"
  :revdesc "5cf8e7bdf0cb"
  :keywords '("git" "tools" "vc")
  :authors '(("Marius Vollmer" . "marius.vollmer@gmail.com")
             ("Jonas Bernoulli" . "emacs.magit@jonas.bernoulli.dev"))
  :maintainers '(("Jonas Bernoulli" . "emacs.magit@jonas.bernoulli.dev")
                 ("Kyle Meyer" . "kyle@kyleam.com")))
