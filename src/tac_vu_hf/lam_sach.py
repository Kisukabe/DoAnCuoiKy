"""Làm sạch Hugging Face models, OpenAlex và Hugging Face papers, không sửa dữ liệu gốc."""
from __future__ import annotations

import ast
import json
import logging
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from .lop_co_so import (
    LopCoSo,
    LoiDuLieuError,
    BangRongError,
    ThieuCotError,
    CotToanThieuError,
    thiet_lap_logger,
    DuLieuKhongHopLeError,
)

from .cau_hinh import CauHinh, doc_cau_hinh

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
ARXIV = re.compile(r'(?:arxiv:|arxiv\.org/(?:abs|pdf)/)?(?<![\w.])((?:\d{4}\.\d{4,5}|[a-z][a-z.\-]+/\d{7}))(?:v\d+)?(?![\w.])', re.I)


def _list(value: Any) -> list[str]:
    """Đọc list thật hoặc list được lưu dưới dạng chuỗi."""
    if isinstance(value, (list, tuple, set, np.ndarray)):
        return [str(x).strip() for x in value if x is not None and x is not pd.NA and str(x).strip().lower() not in ('', 'nan', 'none', '<na>')]
    if not isinstance(value, str) or not value.strip():
        return []
    value = value.strip()
    if value.startswith('['):
        for parser in (json.loads, ast.literal_eval):
            try:
                result = parser(value)
                if isinstance(result, (list, tuple)):
                    return _list(result)
            except (ValueError, SyntaxError, TypeError):
                pass
    return [x.strip() for x in value.split(',') if x.strip().lower() not in ('', 'nan', 'none', '<na>')]


def _bool(s: pd.Series) -> pd.Series:
    return s.astype('string').str.strip().str.lower().map({'true': True, '1': True, '1.0': True, 'false': False, '0': False, '0.0': False}).astype('boolean')


def _int(s: pd.Series) -> pd.Series:
    n = pd.to_numeric(s, errors='coerce').replace([np.inf, -np.inf], np.nan)
    return n.where(n.mod(1).eq(0) & n.ge(-(2**63)) & n.lt(2**63)).astype('Int64')


def _date(s: pd.Series) -> pd.Series:
    # Ép riêng các giá trị để hỗ trợ ISO có/không có phần mili giây.
    return pd.to_datetime(s, utc=True, errors='coerce', format='mixed') if int(pd.__version__.split('.')[0]) >= 2 else pd.to_datetime(s, utc=True, errors='coerce')


class LamSachModels(LopCoSo):
    """Pipeline chuẩn hóa model; cấu hình được truyền vào hoặc đọc từ YAML."""
    ALIASES = {'id': ['id','modelId','model_id'], 'created': ['created','createdAt','created_at'], 'task': ['task','pipeline_tag','pipelineTag'], 'downloads': ['downloads'], 'downloads_all': ['downloads_all','downloadsAllTime','downloads_all_time'], 'likes': ['likes'], 'tags': ['tags'], 'private': ['private'], 'disabled': ['disabled'], 'source': ['source','nguon','sample_source','sample'], 'in_likes_sample': ['in_likes_sample','in_first_data'], 'in_downloads_sample': ['in_downloads_sample','in_open_data']}
    COUNTS = ('downloads','downloads_all','likes')
    REQUIRED = ('id','created','downloads','likes')

    def __init__(
        self, cau_hinh: CauHinh | dict[str, Any] | None = None,
        duong_dan: str | Path = DEFAULT_CONFIG_PATH,
        logger: logging.Logger | None = None,
    ) -> None:
        """Nhận cấu hình tập trung hoặc mapping dùng cho kiểm thử."""
        if cau_hinh is None:
            try:
                cau_hinh = doc_cau_hinh(duong_dan)
            except (OSError, ValueError, yaml.YAMLError) as e:
                raise LoiDuLieuError(f'Không đọc được cấu hình: {duong_dan}') from e
        if logger is None:
            logger = thiet_lap_logger(duong_dan=cau_hinh.duong_dan.get('nhat_ky') if isinstance(cau_hinh, CauHinh) else None)
        super().__init__(cau_hinh=cau_hinh, logger=logger)
        try:
            if isinstance(cau_hinh, CauHinh):
                self.cfg = cau_hinh.tham_so
                mapping = pd.read_csv(cau_hinh.duong_dan['task_mapping'], dtype='string')
                if not {'task', 'task_group'}.issubset(mapping.columns):
                    raise ThieuCotError('task_mapping.csv cần cột task và task_group')
                mapping = mapping[['task', 'task_group']].dropna().apply(lambda c: c.str.strip())
                mapping = mapping[(mapping['task'] != '') & (mapping['task_group'] != '')]
                mapping['task'] = mapping['task'].map(self._normalize_task)
                if mapping.groupby('task')['task_group'].nunique().gt(1).any():
                    raise DuLieuKhongHopLeError('Một task có nhiều task_group trong mapping')
                self.groups = dict(zip(mapping['task'], mapping['task_group']))
            elif isinstance(cau_hinh, dict):
                self.cfg = cau_hinh.get('tham_so', cau_hinh)
                groups = self.cfg.get('task_groups', cau_hinh.get('task_groups', {}))
                self.groups = {self._normalize_task(t): g for g, tasks in groups.items() for t in tasks}
            else:
                raise TypeError('Cấu hình phải là CauHinh hoặc dict')
            self.start = pd.to_datetime(self.cfg['ngay_bat_dau'], utc=True).normalize()
            self.end = pd.to_datetime(self.cfg['ngay_khoa_so'], utc=True).normalize()
            self.alias = {self._normalize_task(k): self._normalize_task(v) for k,v in self.cfg.get('task_aliases', {}).items()}
            if pd.isna(self.start) or pd.isna(self.end) or self.start > self.end or not self.groups:
                raise ValueError('Phạm vi ngày hoặc mapping không hợp lệ')
        except (KeyError, ValueError, TypeError, AttributeError, OSError) as e:
            raise DuLieuKhongHopLeError('Kiểm tra tham_so và task_mapping trong cấu hình') from e
        self.groups['no_pipeline_tag'] = 'Unknown'

    @staticmethod
    def _normalize_task(value: Any) -> str:
        if value is None or value is pd.NA:
            return "no_pipeline_tag"
        task = str(value).strip().lower()
        if task in ("", "nan", "none", "<na>", "no_pipeline_tag", "no-pipeline-tag", "no pipeline tag"):
            return "no_pipeline_tag"
        return re.sub(r"[\s_]+", "-", task)

    @classmethod
    def build_colmap(cls, df: pd.DataFrame) -> dict[str, str]:
        """Trả về ánh xạ tên cột hiện có sang tên chuẩn."""
        return {a: canonical for canonical, aliases in cls.ALIASES.items() for a in aliases if a in df.columns}

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiểm tra sai kiểu, bảng rỗng, thiếu cột hoặc nhãn cột trùng."""
        if not isinstance(df, pd.DataFrame): raise DuLieuKhongHopLeError('Đầu vào phải là DataFrame')
        if df.empty: raise BangRongError('Bảng đầu vào rỗng')
        if not df.columns.is_unique: raise DuLieuKhongHopLeError('Nhãn cột bị trùng')
        missing = set(self.REQUIRED) - set(self.build_colmap(df).values())
        if missing: raise ThieuCotError(f'Thiếu cột: {sorted(missing)}')

    def chuan_hoa_ten_cot(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gộp alias cột, ưu tiên tên chuẩn, bổ sung cột tùy chọn."""
        out = df.copy(deep=True)
        for target, aliases in self.ALIASES.items():
            cols = [a for a in aliases if a in out]
            if cols:
                s = out[cols[0]].copy()
                for c in cols[1:]:
                    conflict = s.notna() & out[c].notna() & s.astype(str).ne(out[c].astype(str))
                    if conflict.any(): self.logger.warning('Xung đột alias %s/%s: %d', target,c,conflict.sum())
                    s = s.combine_first(out[c])
                out = out.drop(columns=cols)
                out[target] = s
            elif target not in self.REQUIRED:
                out[target] = pd.NA
        return out

    @staticmethod
    def chuan_hoa_tags(value: Any) -> list[str]:
        """Chuẩn hóa tags thành list duy nhất, giữ thứ tự."""
        return list(dict.fromkeys(x.strip() for x in _list(value) if x.strip()))

    def khu_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gộp theo ID, giữ cờ nguồn, ưu tiên bản có snapshot mới nhất nếu có."""
        out = df.copy()
        out['id'] = out['id'].astype('string').str.strip().replace('',pd.NA)
        source = out['source'].astype('string').str.lower().str.strip()
        for col, labels in [('in_likes_sample', ['first_data','likes','top_likes','likes_sample','both']), ('in_downloads_sample',['open_data','downloads','top_downloads','downloads_sample','both'])]:
            inferred = source.isin(labels)
            known = _bool(out[col])
            out[col] = (known | inferred).where(known.notna() | inferred, pd.NA)
        # Không gộp các bản ghi không có ID thành một model giả.
        invalid = out[out['id'].isna()]
        out = out[out['id'].notna()].copy()
        for c in ('collected_at','snapshot_at','fetched_at'):
            if c in out:
                out = out.assign(_snapshot=_date(out[c])).sort_values('_snapshot', ascending=False, na_position='last', kind='stable').drop(columns='_snapshot')
                break
        dup = out['id'].duplicated(keep=False)
        dedup = out[~dup].copy()
        rows = []
        for mid, g in out[dup].groupby('id',sort=False):
            row = g.iloc[0].to_dict()
            for c in g.columns:
                vals = g[c].dropna()
                if c in ('in_likes_sample','in_downloads_sample'):
                    b = _bool(g[c]).dropna()
                    row[c] = bool(b.any()) if len(b) else pd.NA
                elif c in ('private', 'disabled'):
                    row[c] = _bool(g[c]).iloc[0]
                elif c == 'source':
                    row[c] = vals.iloc[0] if len(vals) else pd.NA
                elif c == 'tags':
                    row[c] = list(dict.fromkeys(t for v in g[c] for t in self.chuan_hoa_tags(v)))
                elif len(vals):
                    row[c] = vals.iloc[0]
                    if vals.astype(str).nunique() > 1: self.logger.debug('Xung đột %s/%s',mid,c)
            rows.append(row)
        if rows: dedup = pd.concat([dedup,pd.DataFrame(rows)],ignore_index=True)
        self.logger.info('Số dòng trùng ID đã gộp: %d',len(out)-len(dedup))
        out = self.ep_kieu(pd.concat([dedup, invalid], ignore_index=True))
        first = out['in_likes_sample'].fillna(False)
        opened = out['in_downloads_sample'].fillna(False)
        out.loc[first, 'source'] = 'first_data'
        out.loc[opened, 'source'] = 'open_data'
        out.loc[first & opened, 'source'] = 'both'
        out['in_first_data'] = out['in_likes_sample']
        out['in_open_data'] = out['in_downloads_sample']
        return out

    def ep_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ép ngày UTC, bộ đếm Int64, cờ Boolean và tags."""
        out = df.copy()
        out['created'] = _date(out['created'])
        for c in self.COUNTS: out[c] = _int(out[c])
        for c in ('private','disabled','in_likes_sample','in_downloads_sample'): out[c] = _bool(out[c])
        out['tags'] = out['tags'].map(self.chuan_hoa_tags)
        return out

    def loc_pham_vi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loại ID/ngày thiếu, ngoài khoảng ngày, private/disabled, số âm."""
        mask = df['id'].notna() & df['created'].ge(self.start) & df['created'].lt(self.end.normalize()+pd.Timedelta(days=1))
        for c in ('private','disabled'): mask &= ~df[c].fillna(False)
        for c in self.COUNTS: mask &= df[c].ge(0).fillna(True)
        self.logger.info('Dòng bị loại khi lọc: %d',int((~mask).sum()))
        return df.loc[mask].copy()

    def chuan_hoa_tac_vu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ưu tiên task gốc; nếu thiếu/không hợp lệ, tìm task duy nhất từ tags."""
        out = df.copy()
        def normalize(v: Any) -> str:
            t = self._normalize_task(v)
            return self.alias.get(t,t)
        def choose(row: pd.Series) -> tuple[str,str]:
            t = normalize(row['task'])
            if t in self.groups and t not in ('no_pipeline_tag', 'no-pipeline-tag'): return t,'pipeline_tag'
            hits = list(dict.fromkeys(normalize(x) for x in row['tags'] if normalize(x) in self.groups and normalize(x) != 'no_pipeline_tag'))
            if len(hits)==1: return hits[0],'tags'
            return 'no_pipeline_tag','missing' if not hits else 'ambiguous_tags'
        pairs = [choose(row) for _,row in out.iterrows()]
        out['task'] = [p[0] for p in pairs]
        out['task_source'] = [p[1] for p in pairs]
        out['task_group'] = out['task'].map(self.groups).fillna('Unknown')
        return out

    @staticmethod
    def trich_arxiv(value: Any) -> list[str]:
        """Trích mã arXiv, bỏ hậu tố phiên bản và trùng lặp."""
        return list(dict.fromkeys(m.group(1).lower() for m in ARXIV.finditer(str(value))))

    @staticmethod
    def trich_arxiv_co_nguon(value: Any) -> list[str]:
        mau = re.compile(r'(?:arxiv\s*:\s*|arxiv\.org/(?:abs|pdf)/|10\.48550/arxiv\.)(\d{4}\.\d{4,5}|[a-z][a-z.\-]+/\d{7})(?:v\d+)?(?![\w])', re.I)
        return list(dict.fromkeys(m.group(1).lower() for m in mau.finditer(str(value))))

    def them_cot_dan_xuat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tạo các biến thời gian, log1p, tốc độ tải và mã arXiv."""
        out = df.copy()
        out['year'] = out['created'].dt.year.astype('Int64')
        out['quarter'] = out['created'].dt.tz_localize(None).dt.to_period('Q').astype(str)
        for c in self.COUNTS: out['log_'+c] = np.log1p(out[c].astype(float))
        out['age_months'] = ((self.end.normalize()+pd.Timedelta(days=1)-out['created']).dt.total_seconds()/86400/30.4375).clip(lower=0)
        out['downloads_per_month'] = out['downloads_all'].astype(float).div(out['age_months'].where(out['age_months'].ge(1)))
        out['likes_per_1k_downloads'] = 1000*out['likes'].astype(float).div(out['downloads'].astype(float).where(out['downloads'].gt(0)))
        out['arxiv_ids'] = out['tags'].map(lambda x: list(dict.fromkeys(a for t in x if 'arxiv' in t.lower() for a in self.trich_arxiv_co_nguon(t))))
        return out

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thực hiện bước 2–7; trả về DataFrame mới, không ghi tệp."""
        self.kiem_tra_dau_vao(df)
        out = df
        for ten, ham in (
            ('Chuẩn hóa tên cột', self.chuan_hoa_ten_cot),
            ('Ép kiểu', self.ep_kieu),
            ('Gộp ID trùng', self.khu_trung),
            ('Lọc phạm vi', self.loc_pham_vi),
            ('Chuẩn hóa tác vụ', self.chuan_hoa_tac_vu),
            ('Tạo biến dẫn xuất', self.them_cot_dan_xuat),
        ):
            truoc = len(out)
            out = ham(out)
            if out.empty:
                raise BangRongError(f'Không còn dữ liệu sau bước {ten}')
            self.ghi_buoc(ten, f'{truoc} -> {len(out)} dòng')
        for cot in self.REQUIRED:
            if out[cot].isna().all():
                raise CotToanThieuError(f'Cột bắt buộc toàn thiếu: {cot}')
        return out.reset_index(drop=True)

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str,int]:
        """Đếm lỗi kiểu, trùng ID, ô thiếu được bổ sung và task đổi trên ID còn lại.

        Đếm lỗi kiểu trên bảng gốc; không tính dòng bị lọc là ô thiếu đã sửa.
        """
        self.kiem_tra_dau_vao(truoc)
        a = self.chuan_hoa_ten_cot(truoc)
        a['id'] = a['id'].astype('string').str.strip().replace('',pd.NA)
        dup = int(a['id'].dropna().duplicated().sum())
        typed = self.ep_kieu(a)
        cols = ['created',*self.COUNTS,'private','disabled','in_likes_sample','in_downloads_sample']
        wrong = sum(int((a[c].notna() & typed[c].isna()).sum()) for c in cols)
        if not isinstance(sau, pd.DataFrame): raise DuLieuKhongHopLeError('Bảng sau phải là DataFrame')
        if not {'id', 'task'}.issubset(sau.columns): raise ThieuCotError('Bảng sau cần id và task')
        if sau['id'].duplicated().any(): raise DuLieuKhongHopLeError('Bảng sau còn ID trùng')
        b = sau.set_index('id')
        a = a.dropna(subset=['id']).drop_duplicates('id').set_index('id')
        ids = a.index.intersection(b.index)
        a,b = a.loc[ids].reset_index(drop=True),b.loc[ids].reset_index(drop=True)
        common = [c for c in a.columns if c in b and c not in ('tags','task')]
        missing = sum(int((a[c].isna() & b[c].notna()).sum()) for c in common)
        changed = int((a['task'].astype('string').fillna('') != b['task'].astype('string').fillna('')).sum())
        missing += int((a['task'].isna() & b['task'].notna() & b['task'].ne('no_pipeline_tag')).sum())
        return {'gia_tri_thieu':missing,'ban_ghi_trung':dup,'kieu_sai':wrong,'danh_muc_chuan_hoa':changed}


class LamSachPapers(LopCoSo):
    """Chuẩn hóa OpenAlex và Hugging Face papers; liên kết paper–task."""
    def __init__(self, models_cleaner: LamSachModels | None = None,
                 cau_hinh: CauHinh | dict[str, Any] | None = None,
                 logger: logging.Logger | None = None) -> None:
        self.models_cleaner = models_cleaner if models_cleaner is not None else LamSachModels(cau_hinh, logger=logger)
        super().__init__(self.models_cleaner.cau_hinh, logger if logger is not None else self.models_cleaner.logger)

    @staticmethod
    def _text(value: Any) -> str | None:
        if isinstance(value, str) and value.strip():
            return value.strip()
        return None

    def chuan_hoa_nguon(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chiếu hai schema thô sang các cột phục vụ EDA; giữ metadata khác ở raw."""
        rows = []
        cols = ['source', 'paper', 'id', 'doi', 'title', 'publication_date',
                'cited_by_count', 'primary_topic', 'numComments', '_snapshot_date']
        for r in df.reindex(columns=cols).to_dict('records'):
            p = r['paper']
            hf = isinstance(p, dict)
            source = r['source']
            if self._text(source) in ('openalex', 'huggingface') and (source == 'huggingface') != hf:
                self.logger.warning('Bỏ bản ghi papers có schema không khớp nguồn')
                continue
            doi = self._text(r['doi']) if not hf else None
            if doi:
                doi = re.sub(r'^(?:https?://(?:dx\.)?doi.org/|doi:\s*)', '', doi.lower())
            oa = self._text(r['id']) if not hf else None
            if oa:
                oa = re.sub(r'^https?://openalex.org/', '', oa, flags=re.I)
            arxiv = (LamSachModels.trich_arxiv(p.get('id')) if hf else
                     LamSachModels.trich_arxiv_co_nguon('https://doi.org/' + doi) if doi else [])
            aid = arxiv[0] if arxiv else None
            topic = r['primary_topic']
            rows.append({
                'openalex_id': oa, 'doi': doi, 'arxiv_id': aid,
                'title': (p.get('title') or r['title']) if hf else r['title'],
                'publication_date': p.get('publishedAt') if hf else r['publication_date'],
                'cited_by_count': None if hf else r['cited_by_count'],
                'hf_upvotes': p.get('upvotes') if hf else None,
                'hf_num_comments': r['numComments'] if hf else None,
                'hf_github_stars': p.get('githubStars') if hf else None,
                'hf_snapshot_date': r['_snapshot_date'] if hf else None,
                'hf_withdrawn_at': p.get('withdrawnAt') if hf else None,
                'primary_topic': topic.get('display_name') if isinstance(topic, dict) else None,
                'in_openalex': not hf, 'in_huggingface': hf,
            })
        out = pd.DataFrame(rows)
        if out.empty:
            raise BangRongError('Không có papers hợp lệ theo schema nguồn')
        out['publication_date'] = _date(out['publication_date'])
        out['hf_snapshot_date'] = _date(out['hf_snapshot_date'])
        out['hf_withdrawn_at'] = _date(out['hf_withdrawn_at'])
        for c in ('cited_by_count', 'hf_upvotes', 'hf_num_comments', 'hf_github_stars'):
            out[c] = _int(out[c])
            out[c] = out[c].where(out[c].ge(0))
        return out

    def khu_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gộp theo arXiv, DOI hoặc OpenAlex ID; không ghép mờ theo tiêu đề."""
        out = df.copy()
        # Dùng khóa arXiv chung cho hai nguồn; DOI và OpenAlex ID làm khóa dự phòng.
        out['work_id'] = ('arxiv:' + out['arxiv_id'].astype('string')).fillna(
            'doi:' + out['doi'].astype('string')).fillna(
            'openalex:' + out['openalex_id'].astype('string'))
        out = out.dropna(subset=['work_id'])
        # Ưu tiên ngày xuất bản arXiv và metadata HF mới nhất, citation lấy từ OA.
        out = out.sort_values(['in_huggingface','hf_snapshot_date'], ascending=False, kind='stable')
        flags = ['in_openalex','in_huggingface']
        agg = {c: 'first' for c in out.columns if c not in ['work_id', *flags]}
        agg.update({c: 'max' for c in flags})
        # Nếu một arXiv có nhiều bản ghi OA, lấy citation lớn nhất, không cộng dồn.
        agg['cited_by_count'] = 'max'
        out = out.groupby('work_id', sort=False, as_index=False).agg(agg)
        out['source'] = np.select([out['in_openalex'] & out['in_huggingface'], out['in_openalex']], ['both','openalex'], default='huggingface')
        out['arxiv_ids'] = out['arxiv_id'].map(lambda x: [x] if pd.notna(x) else [])
        return out

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuẩn hóa hai nguồn, khử trùng rồi lọc theo ngày xuất bản."""
        if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
            raise DuLieuKhongHopLeError('Papers phải là DataFrame có tên cột duy nhất')
        if df.empty:
            raise BangRongError('Papers rỗng')
        if not {'paper', 'id'}.intersection(df.columns):
            raise ThieuCotError('Papers thiếu trường paper hoặc id')
        out = self.chuan_hoa_nguon(df)
        self.ghi_buoc('Chuẩn hóa papers', f'{len(df)} -> {len(out)} dòng')
        out = self.khu_trung(out)
        self.ghi_buoc('Khử trùng papers', f'{len(out)} work_id duy nhất')
        start, end = self.models_cleaner.start, self.models_cleaner.end
        out = out.loc[out['publication_date'].ge(start) & out['publication_date'].lt(end + pd.Timedelta(days=1))].copy()
        if out.empty:
            raise BangRongError('Không còn papers sau khi lọc')
        out['year'] = out['publication_date'].dt.year.astype('Int64')
        self.ghi_buoc('Lọc phạm vi papers', f'{len(out)} dòng')
        return out.reset_index(drop=True)

    def merge_paper_task(self, papers: pd.DataFrame, models: pd.DataFrame) -> pd.DataFrame:
        """Nối qua arXiv; mỗi work_id–task chỉ xuất hiện một lần."""
        p = papers.drop(columns='arxiv_id', errors='ignore').copy()
        p['arxiv_id'] = p.pop('arxiv_ids').map(_list)
        p = p.explode('arxiv_id').dropna(subset=['arxiv_id'])
        m = models[['arxiv_ids','task','task_group']].copy()
        m['arxiv_id'] = m.pop('arxiv_ids').map(_list)
        m = m.explode('arxiv_id').dropna(subset=['arxiv_id']).drop_duplicates()
        ket_qua = p.merge(m, on='arxiv_id', how='inner', validate='many_to_many')
        ket_qua = ket_qua.drop_duplicates(['work_id','task']).reset_index(drop=True)
        self.ghi_buoc('Nối paper-task', f'{len(ket_qua)} liên kết; {papers.work_id.nunique()-ket_qua.work_id.nunique()} papers chưa ghép')
        return ket_qua


def tao_models_papers_linkage(
    models: pd.DataFrame,
    papers: pd.DataFrame,
) -> pd.DataFrame:
    """Thêm trạng thái nghiên cứu và số paper trùng arxiv_ids cho mỗi model."""
    if not isinstance(models, pd.DataFrame) or not isinstance(papers, pd.DataFrame):
        raise DuLieuKhongHopLeError('Models và papers phải là DataFrame')
    if 'arxiv_ids' not in models.columns or 'arxiv_ids' not in papers.columns:
        raise ThieuCotError('Models hoặc papers thiếu cột arxiv_ids')

    models_out = models.copy().reset_index(drop=True)
    paper_key = 'work_id'
    if paper_key not in papers.columns:
        raise ThieuCotError('Papers thiếu cột work_id')

    def chuan_arxiv(values: Any) -> list[str]:
        return list(dict.fromkeys(
            str(value).strip().lower()
            for value in _list(values)
            if str(value).strip()
        ))

    m = models_out[['arxiv_ids']].copy()
    m['_model_row'] = range(len(m))
    m['_arxiv_id'] = m.pop('arxiv_ids').map(chuan_arxiv)
    m = m.explode('_arxiv_id').dropna(subset=['_arxiv_id'])
    m = m.loc[m['_arxiv_id'].ne('')]

    p = papers[[paper_key, 'arxiv_ids']].copy()
    p['_paper_row'] = range(len(p))
    p['_paper_key'] = p[paper_key].fillna('').astype(str)
    p['_paper_key'] = p['_paper_key'].mask(p['_paper_key'].eq(''), p['_paper_row'].map(lambda x: f'row:{x}'))
    p['_arxiv_id'] = p.pop('arxiv_ids').map(chuan_arxiv)
    p = p.explode('_arxiv_id').dropna(subset=['_arxiv_id'])
    p = p.loc[p['_arxiv_id'].ne(''), ['_paper_key', '_arxiv_id']]
    p = p.drop_duplicates(['_paper_key', '_arxiv_id'])

    so_paper = pd.Series(0, index=models_out.index, dtype='int64')
    if not m.empty and not p.empty:
        liens = m.merge(p, on='_arxiv_id', how='inner', validate='many_to_many')
        if not liens.empty:
            counts = liens.groupby('_model_row')['_paper_key'].nunique()
            so_paper = so_paper.add(counts.reindex(models_out.index, fill_value=0), fill_value=0).astype('int64')

    models_out['n_linked_papers'] = so_paper
    models_out['research_status'] = np.where(models_out['n_linked_papers'].gt(0), 'linked', 'unlinked')
    return models_out


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """API công khai: làm sạch models, không ghi tệp."""
    return LamSachModels().chay(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str,int]:
    """API công khai: trả về đúng bốn chỉ số làm sạch."""
    return LamSachModels().thong_ke(truoc,sau)


def xuat_ba_bang_sach(
    models_raw: pd.DataFrame,
    papers_raw: pd.DataFrame,
    cau_hinh: CauHinh,
    logger: logging.Logger | None = None,
) -> dict[str, pd.DataFrame]:
    """Làm sạch hai bảng thô và xuất ba bảng sạch cùng bảng linkage."""
    cleaner = LamSachModels(cau_hinh, logger=logger)
    models_clean = cleaner.chay(models_raw)
    papers_cleaner = LamSachPapers(cleaner)
    papers_clean = papers_cleaner.chay(papers_raw)
    ket_qua = {
        "models_clean": models_clean,

        "papers_clean": papers_clean,

        "paper_task_clean":
            papers_cleaner.merge_paper_task(
                papers_clean,
                models_clean
            ),

        "models_papers_linkage":
            tao_models_papers_linkage(models_clean, papers_clean),
    }
    for cot in ("in_likes_sample", "in_downloads_sample"):
        if not models_clean[cot].fillna(False).any():
            cleaner.logger.warning("Không có model thuộc mẫu %s; kiểm tra cờ nguồn", cot)
    if ket_qua["paper_task_clean"].empty:
        cleaner.logger.warning("Bảng paper_task_clean rỗng; kiểm tra arXiv")
    thu_muc = cau_hinh.duong_dan['processed']
    thu_muc.mkdir(parents=True, exist_ok=True)
    for ten, bang in ket_qua.items():
        bang.to_csv(thu_muc / f'{ten}.csv', index=False, encoding='utf-8-sig')
        cleaner.ghi_buoc('Xuất bảng sạch', f'{ten}: {len(bang)} dòng')
    return ket_qua


# Giữ tương thích với tên hàm trước khi refactor.
_bang_sach = xuat_ba_bang_sach
