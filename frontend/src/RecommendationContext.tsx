import {t} from './i18n'

export function RecommendationContext({value,available,busy,unknown,onChange}:{value:string;available:string[];busy:boolean;unknown:number;onChange:(value:string)=>void}){
  return <fieldset className="recommendation-context">
    <legend>{t("Bộ gợi ý")}</legend>
    <label htmlFor="recommendation-context">{t("Chọn bộ gợi ý")}</label>
    <select id="recommendation-context" value={value} disabled={busy} onChange={e=>onChange(e.target.value)} aria-describedby="context-help">
      <option value="legacy">{t("Gốc")}</option>
      <option value="f3" disabled={!available.includes('f3')}>{t("Mở rộng")}</option>
    </select>
    <p id="context-help">{t("Mỗi bộ dùng một danh mục game riêng. Đổi bộ không thay đổi sở thích hay game đã lưu.")}</p>
    {!available.includes('f3')&&<p>{t("Bộ mở rộng chưa sẵn sàng. Bạn vẫn có thể dùng bộ gốc.")}</p>}
    {unknown>0&&<p role="status">{t("Số game yêu thích nằm ngoài danh mục đang chọn:")} <strong>{unknown}</strong>. {t("Các game này vẫn được giữ trong hồ sơ.")}</p>}
  </fieldset>
}
