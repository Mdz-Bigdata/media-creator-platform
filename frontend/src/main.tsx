import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { ConfigProvider, theme } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'
import relativeTime from 'dayjs/plugin/relativeTime'
import timezone from 'dayjs/plugin/timezone'
import utc from 'dayjs/plugin/utc'
import App from './App.tsx'
import './index.css'

// 配置dayjs插件
dayjs.extend(relativeTime)
dayjs.extend(timezone)
dayjs.extend(utc)

// 设置dayjs中文和时区
dayjs.locale('zh-cn')
dayjs.tz.setDefault('Asia/Shanghai')

ReactDOM.createRoot(document.getElementById('root')!).render(
  <ConfigProvider 
    locale={zhCN}
    theme={{
      algorithm: theme.darkAlgorithm,
      token: {
        colorPrimary: '#4facfe',
        colorBgBase: 'transparent',
        colorBgContainer: 'rgba(26, 26, 26, 0.4)',
        colorBgElevated: 'rgba(30, 30, 30, 0.8)',
        colorBorder: 'rgba(255, 255, 255, 0.12)',
        borderRadius: 8,
        fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif"
      },
      components: {
        Card: {
          borderRadius: 16,
          colorBgContainer: 'rgba(26, 26, 26, 0.6)',
        },
        Button: {
          borderRadius: 8,
          controlHeight: 38,
        },
        Input: {
          colorBgContainer: 'rgba(255, 255, 255, 0.04)',
          borderRadius: 8,
        },
        Modal: {
          contentBg: 'rgba(20, 20, 20, 0.85)',
          headerBg: 'transparent',
        }
      }
    }}
  >
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </ConfigProvider>,
)