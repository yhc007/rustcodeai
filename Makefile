# RustCodeAI Makefile

INSTALL_DIR := $(HOME)/.rustcodeai
BIN_DIR := $(HOME)/bin
TOOLS := ask-code git-msg rust-explain doc-gen test-gen refactor review bench-hint

.PHONY: install uninstall update deps models clean help

help:
	@echo "RustCodeAI 🦀🤖"
	@echo ""
	@echo "사용법:"
	@echo "  make install    설치"
	@echo "  make uninstall  제거"
	@echo "  make update     업데이트"
	@echo "  make deps       의존성 설치 (mlx-lm)"
	@echo "  make models     모델 다운로드"
	@echo ""

deps:
	@echo "📦 mlx-lm 설치 중..."
	pip3 install --quiet --upgrade mlx-lm
	@echo "✅ 완료"

install: deps
	@echo "📥 설치 중..."
	@mkdir -p $(BIN_DIR)
	@for tool in $(TOOLS); do \
		if [ -f $$tool ]; then \
			chmod +x $$tool; \
			ln -sf $(CURDIR)/$$tool $(BIN_DIR)/$$tool; \
			echo "  ✓ $$tool"; \
		fi \
	done
	@echo ""
	@echo "✅ 설치 완료!"
	@echo "   PATH에 $(BIN_DIR) 확인: export PATH=\"\$$HOME/bin:\$$PATH\""

uninstall:
	@echo "🗑️  제거 중..."
	@for tool in $(TOOLS); do \
		rm -f $(BIN_DIR)/$$tool; \
	done
	@echo "✅ 제거 완료"

update:
	@echo "🔄 업데이트 중..."
	git pull
	@$(MAKE) install
	@echo "✅ 업데이트 완료"

models:
	@echo "📥 모델 다운로드..."
	@echo ""
	@echo "1.5B (빠름, 0.9GB):"
	python3 -c "from mlx_lm import load; load('mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit')"
	@echo ""
	@echo "7B (기본, 4.4GB):"
	python3 -c "from mlx_lm import load; load('mlx-community/Qwen2.5-Coder-7B-Instruct-4bit')"
	@echo ""
	@echo "✅ 모델 준비 완료"

models-all: models
	@echo ""
	@echo "14B (고품질, 8.4GB):"
	python3 -c "from mlx_lm import load; load('mlx-community/Qwen2.5-Coder-14B-Instruct-4bit')"
	@echo ""
	@echo "✅ 전체 모델 준비 완료"

clean:
	@echo "🧹 캐시 정리..."
	rm -rf ~/.cache/huggingface/hub/models--mlx-community--Qwen*
	@echo "✅ 정리 완료"
