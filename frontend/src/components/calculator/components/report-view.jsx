import { formatMoney } from "../../../lib/format-money";
import Table from "../../generic/table/table";
import styles from "../calculator.module.css";

export default function ReportView({ report, profitHidden }) {
  if (!report) {
    return null;
  }

  return (
    <section>
      <Table>
        <tbody>
          <tr>
            <th scope="row">Цена изделия</th>
            <td>{formatMoney(report.product_price)}</td>
          </tr>
          <tr>
            <th scope="row">Цена тиража</th>
            <td>{formatMoney(report.order_price)}</td>
          </tr>
          <tr className={profitHidden ? styles.sensitiveBlur : undefined}>
            <th scope="row">Прибыль</th>
            <td>{formatMoney(report.income)}</td>
          </tr>
          {report.impositions.map((count, index) => (
            <tr key={index}>
              <th scope="row">{`Часть ${index + 1}: на листе`}</th>
              <td>{count}</td>
            </tr>
          ))}
        </tbody>
      </Table>
    </section>
  );
}