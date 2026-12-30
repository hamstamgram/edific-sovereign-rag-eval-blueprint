.PHONY: parse eval compile

parse:
	python3 eval/run_eval.py --parse-only

eval:
	python3 eval/run_eval.py

compile:
	python3 -m py_compile eval/run_eval.py
