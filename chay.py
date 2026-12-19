"""Điểm vào duy nhất của pipeline EDA Hugging Face."""
from __future__ import annotations

import argparse
import json
import logging
import math
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from src.tac_vu_hf.cau_hinh import CauHinh, doc_cau_hinh
from src.tac_vu_hf.lop_co_so import LoiDuLieuError, thiet_lap_logger

ROOT_DIR = Path(__file__).resolve().parent

BANG_BIEU_DO = {
    'cau1': 'cau1_ty_trong_task_group_theo_nam',
    'cau2': 'cau2_so_sanh_task_group',
    'cau3': 'cau3_xep_hang_va_do_ben',
}


def _doc_csv(tep: Path, **kwargs: Any) -> pd.DataFrame:
    """Đọc kết quả của giai đoạn trước; báo rõ nếu chưa có tệp."""
    if not tep.is_file():
        raise FileNotFoundError(f'Không tìm thấy {tep}. Hãy chạy giai đoạn trước.')
    return pd.read_csv(tep, **kwargs)


def _nap(ch: CauHinh, logger: logging.Logger, tu_dong_tai: bool) -> dict[str, pd.DataFrame]:
    from src.tac_vu_hf.nap import NapDuLieu

    return NapDuLieu(ch, logger=logger).chay(tu_dong_tai=tu_dong_tai, nap_papers=True)


def _lam_sach(ch: CauHinh, logger: logging.Logger, raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    from src.tac_vu_hf.lam_sach import _bang_sach

    return _bang_sach(models_raw=raw['models_raw'], papers_raw=raw['papers_raw'], cau_hinh=ch, logger=logger)


def _doc_models(ch: CauHinh) -> pd.DataFrame:
    return _doc_csv(ch.duong_dan['processed'] / 'models_clean.csv', dtype={
        'id': 'string', 'in_likes_sample': 'boolean', 'in_downloads_sample': 'boolean'})


def _doc_models_linkage(ch: CauHinh) -> pd.DataFrame:
    return _doc_csv(ch.duong_dan['processed'] / 'models_papers_linkage.csv', dtype={'id': 'string'})


def _doc_bang_sach(ch: CauHinh) -> dict[str, pd.DataFrame]:
    p = ch.duong_dan['processed']
    return {'models_clean': _doc_models(ch),
            'papers_clean': _doc_csv(p / 'papers_clean.csv', dtype={'work_id': 'string', 'id': 'string'}),
            'paper_task_clean': _doc_csv(p / 'paper_task_clean.csv', dtype={'work_id': 'string', 'paper_id': 'string'}),
            'models_papers_linkage': _doc_models_linkage(ch)}


def _phan_tich(ch: CauHinh, logger: logging.Logger, sach: dict[str, pd.DataFrame],
               alpha: float | None = None) -> dict[str, pd.DataFrame]:
    from src.tac_vu_hf.phan_tich import PhanTichTacVu

    # Khóa chuẩn hiện tại là work_id; hỗ trợ dữ liệu từ phiên bản cũ.
    papers = sach['papers_clean']
    links = sach['paper_task_clean']
    if 'work_id' not in papers and 'id' in papers:
        papers = papers.rename(columns={'id': 'work_id'})
    if 'work_id' not in links and 'paper_id' in links:
        links = links.rename(columns={'paper_id': 'work_id'})
    return PhanTichTacVu(ch, logger=logger).chay(
        models_clean=sach['models_clean'], papers_clean=papers, paper_task_clean=links,
        models_linkage=sach.get('models_papers_linkage'),
        thu_muc_ra=ch.duong_dan['bang'], luu_ket_qua=True, alpha=alpha)


def _bieu_do(ch: CauHinh, logger: logging.Logger, models: pd.DataFrame,
             bang: dict[str, pd.DataFrame] | None = None) -> list[Path]:
    from src.tac_vu_hf.bieu_do import VeBieuDoTacVu

    def lay(ten: str) -> pd.DataFrame:
        return bang[ten].copy() if bang is not None else _doc_csv(ch.duong_dan['bang'] / f'{ten}.csv')

    cac_bang = {ten: lay(ten) for ten in [
        *BANG_BIEU_DO.values(),
        'cau1_ty_trong_top15_task_theo_nam',
        'cau1_ty_trong_theo_quy',
        'cau2_kiem_tra_do_nhay',
        'cau2_tuong_quan_spearman',
    ]}
    return VeBieuDoTacVu(cau_hinh=ch, logger=logger, thu_muc_ra=ch.duong_dan['hinh'],
                         dpi=int(ch.tham_so.get('dpi', 150))).chay(
                             models, bang_cau1=cac_bang[BANG_BIEU_DO['cau1']],
                             bang_cau2=cac_bang[BANG_BIEU_DO['cau2']],
                             bang_cau3=cac_bang[BANG_BIEU_DO['cau3']], cac_bang=cac_bang)


def _tom_tat(ch: CauHinh, models: pd.DataFrame, bang: dict[str, pd.DataFrame] | None,
             hinh: list[Path] | None = None) -> None:
    from src.tac_vu_hf.phan_tich import tra_loi_cau_hoi

    def chuan_json(x: Any) -> Any:
        if isinstance(x, dict):
            return {k: chuan_json(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [chuan_json(v) for v in x]
        if isinstance(x, float) and not math.isfinite(x):
            return None
        return x

    def tuong_doi(p: Path) -> str:
        import os
        return Path(os.path.relpath(p, ch.thu_muc_goc)).as_posix()

    tep = ch.duong_dan['tom_tat']
    if bang is None:
        # Khi chỉ chạy biểu đồ, giữ tóm tắt của lần phân tích gần nhất.
        if not tep.is_file():
            return
        noi_dung = json.loads(tep.read_text(encoding='utf-8'))
    else:
        noi_dung = {'ket_qua': tra_loi_cau_hoi(models),
                    'bang': [tuong_doi(ch.duong_dan['bang'] / f'{ten}.csv') for ten in bang],
                    'hinh': []}
    if hinh is not None:
        noi_dung['hinh'] = [tuong_doi(Path(p)) for p in hinh]
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps(chuan_json(noi_dung), ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def _in_bang(tieu_de: str, bang: dict[str, pd.DataFrame]) -> None:
    print(f'\n===== {tieu_de} =====')
    for ten, df in bang.items():
        print(f'{ten}: {df.shape[0]:,} dòng × {df.shape[1]} cột')


def main() -> None:
    """Đọc CLI và chạy giai đoạn được chọn, hoặc toàn bộ pipeline."""
    parser = argparse.ArgumentParser(description='Chạy pipeline đồ án Tác vụ AI trên Hugging Face')
    parser.add_argument('--giai-doan', choices=['nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca'], default='tat-ca')
    parser.add_argument('--cau-hinh', default='cau_hinh.yaml', help='Đường dẫn YAML, tương đối với thư mục dự án.')
    parser.add_argument('--tu-dong-tai', action='store_true', help='Cho phép tải JSONL còn thiếu từ Hugging Face.')
    parser.add_argument('--alpha', type=float, default=None,
                        help='Mức ý nghĩa Mann-Whitney U (0 < alpha < 1); mặc định 0.05.')
    args = parser.parse_args()
    gd = args.giai_doan
    logger: logging.Logger | None = None
    try:
        tep_cau_hinh = Path(args.cau_hinh)
        if not tep_cau_hinh.is_absolute():
            tep_cau_hinh = ROOT_DIR / tep_cau_hinh
        ch = doc_cau_hinh(tep_cau_hinh)
        logger = thiet_lap_logger(duong_dan=ch.duong_dan['nhat_ky'])
        logger.info('Bắt đầu giai đoạn %s', gd)

        if gd in ('nap', 'lam-sach', 'tat-ca'):
            raw = _nap(ch, logger, args.tu_dong_tai)
            _in_bang('DỮ LIỆU THÔ', raw)
            if gd == 'nap':
                print(f'[xong] {gd}')
                logger.info('Hoàn thành giai đoạn %s', gd)
                return
            sach = _lam_sach(ch, logger, raw)
            _in_bang('DỮ LIỆU SẠCH', sach)
            if gd == 'lam-sach':
                print(f'[xong] {gd}')
                logger.info('Hoàn thành giai đoạn %s', gd)
                return
        elif gd == 'phan-tich':
            sach = _doc_bang_sach(ch)

        if gd in ('phan-tich', 'tat-ca'):
            bang = _phan_tich(ch, logger, sach, alpha=args.alpha)
            _in_bang('KẾT QUẢ PHÂN TÍCH', bang)
            _tom_tat(ch, sach['models_clean'], bang)
            if gd == 'phan-tich':
                print(f'[xong] {gd}')
                logger.info('Hoàn thành giai đoạn %s', gd)
                return
            models = sach['models_papers_linkage']
        else:  # bieu-do: dùng kết quả đã xuất, không chạy lại phân tích.
            models = _doc_models_linkage(ch)
            bang = None

        hinh = _bieu_do(ch, logger, models, bang)
        _tom_tat(ch, models, None, hinh)
        print(f'\nĐã xuất {len(hinh)} biểu đồ vào {ch.duong_dan["hinh"]}')
        print(f'[xong] {gd}')
        logger.info('Hoàn thành giai đoạn %s', gd)
    except (LoiDuLieuError, FileNotFoundError, ValueError, OSError) as exc:
        if logger is not None:
            logger.error('Lỗi ở giai đoạn %s: %s', gd, exc)
        print(f'[loi] {exc}', file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == '__main__':
    main()
