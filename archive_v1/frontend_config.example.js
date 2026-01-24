/**
 * DeepSeek PM Agent - 前端配置示例
 * 
 * 将此文件复制到你的前端项目中，并根据实际情况修改配置
 */

// API配置
const API_CONFIG = {
  // 开发环境
  development: {
    baseURL: 'http://localhost:8000',
    apiKey: process.env.REACT_APP_DEEPSEEK_API_KEY || '', // React
    // 或使用: import.meta.env.VITE_DEEPSEEK_API_KEY // Vite
  },
  
  // 生产环境
  production: {
    baseURL: 'https://your-api-domain.com',
    apiKey: process.env.REACT_APP_DEEPSEEK_API_KEY || '',
  }
};

// 当前环境
const env = process.env.NODE_ENV || 'development';
const config = API_CONFIG[env];

// API端点
export const API_ENDPOINTS = {
  health: `${config.baseURL}/health`,
  process: `${config.baseURL}/api/process`,
  upload: `${config.baseURL}/api/upload`,
  generatePDF: `${config.baseURL}/api/generate-pdf`,
  processAndPDF: `${config.baseURL}/api/process-and-pdf`,
};

// API服务类
export class PMAgentAPI {
  /**
   * 健康检查
   */
  static async healthCheck() {
    const response = await fetch(API_ENDPOINTS.health);
    return await response.json();
  }

  /**
   * 处理反馈数据
   * @param {Object} data - 处理请求数据
   */
  static async processFeedback(data) {
    const response = await fetch(API_ENDPOINTS.process, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        ...data,
        api_key: data.api_key || config.apiKey,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '处理失败');
    }

    return await response.json();
  }

  /**
   * 上传文件并处理
   * @param {File} file - 上传的文件
   * @param {Object} productInfo - 产品信息
   */
  static async uploadAndProcess(file, productInfo) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('product_name', productInfo.name);
    formData.append('product_description', productInfo.description);
    formData.append('product_mode', productInfo.mode || 'ToC');
    
    if (productInfo.api_key || config.apiKey) {
      formData.append('api_key', productInfo.api_key || config.apiKey);
    }

    const response = await fetch(API_ENDPOINTS.upload, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '文件处理失败');
    }

    return await response.json();
  }

  /**
   * 生成PDF报告
   * @param {Object} resultData - 处理结果数据
   * @param {number} feedbackCount - 反馈数量
   */
  static async generatePDF(resultData, feedbackCount = null) {
    const url = new URL(API_ENDPOINTS.generatePDF);
    if (feedbackCount) {
      url.searchParams.append('feedback_count', feedbackCount);
    }

    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(resultData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'PDF生成失败');
    }

    const blob = await response.blob();
    return blob;
  }

  /**
   * 下载PDF文件
   * @param {Blob} blob - PDF Blob对象
   * @param {string} filename - 文件名
   */
  static downloadPDF(blob, filename = 'prd_report.pdf') {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
  }

  /**
   * 一站式处理：处理数据并生成PDF
   * @param {Object} data - 处理请求数据
   */
  static async processAndGeneratePDF(data) {
    const response = await fetch(API_ENDPOINTS.processAndPDF, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        ...data,
        api_key: data.api_key || config.apiKey,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || '处理失败');
    }

    const blob = await response.blob();
    return blob;
  }
}

// React Hook 示例
export function usePMAgent() {
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState(null);
  const [result, setResult] = React.useState(null);

  const process = async (data) => {
    setLoading(true);
    setError(null);
    try {
      const response = await PMAgentAPI.processFeedback(data);
      setResult(response);
      return response;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const upload = async (file, productInfo) => {
    setLoading(true);
    setError(null);
    try {
      const response = await PMAgentAPI.uploadAndProcess(file, productInfo);
      setResult(response);
      return response;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return { process, upload, loading, error, result };
}

// 使用示例
/*
import { PMAgentAPI } from './frontend_config';

// 示例1：处理反馈数据
async function handleProcess() {
  try {
    const result = await PMAgentAPI.processFeedback({
      product_name: '我的产品',
      product_description: '产品描述',
      product_mode: 'ToC',
      feedback_data: [
        {
          id: 'F001',
          source: 'AppStore',
          user_level: 'VIP',
          content: '反馈内容'
        }
      ]
    });
    console.log('处理结果:', result);
  } catch (error) {
    console.error('处理失败:', error);
  }
}

// 示例2：上传文件
async function handleUpload(file) {
  try {
    const result = await PMAgentAPI.uploadAndProcess(file, {
      name: '我的产品',
      description: '产品描述',
      mode: 'ToC'
    });
    console.log('处理结果:', result);
  } catch (error) {
    console.error('上传失败:', error);
  }
}

// 示例3：生成PDF
async function handleGeneratePDF(resultData) {
  try {
    const blob = await PMAgentAPI.generatePDF(resultData);
    PMAgentAPI.downloadPDF(blob, 'prd_report.pdf');
  } catch (error) {
    console.error('PDF生成失败:', error);
  }
}
*/

