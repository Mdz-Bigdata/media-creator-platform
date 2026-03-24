import { useState, useCallback, useRef, useEffect } from 'react';
import { useWebSocket, TaskProgressUpdateMessage } from './useWebSocket';
import { projectApi } from '../services/api';

export interface TaskProgressState {
  task_id: string;
  project_id?: string;
  progress: number;
  step: number;
  total: number;
  phase: string;
  message: string;
  status: string;
  seq: number;
  ts: number;
  meta?: any;
  last_updated: number;
}

export interface UseTaskProgressOptions {
  userId: string;
  taskId: string;
  onProgressUpdate?: (state: TaskProgressState) => void;
  onTaskComplete?: (state: TaskProgressState) => void;
  onTaskFailed?: (state: TaskProgressState) => void;
}

export const useTaskProgress = (options: UseTaskProgressOptions) => {
  const { userId, taskId, onProgressUpdate, onTaskComplete, onTaskFailed } = options;
  
  const [taskState, setTaskState] = useState<TaskProgressState | null>(null);
  const [isSubscribed, setIsSubscribed] = useState(false);
  const [lastSeq, setLastSeq] = useState(0);
  const [lastTs, setLastTs] = useState(0);
  const finalStateChecked = useRef(false);

  // 处理WebSocket消息
  const handleWebSocketMessage = useCallback((message: any) => {
    if (message.type === 'task_progress_update' && message.task_id === taskId) {
      const progressMessage = message as TaskProgressUpdateMessage;
      const projectId = progressMessage.project_id;
      
      // 消息去重和排序检查
      const messageSeq = progressMessage.seq ?? 0;
      const messageTs = progressMessage.ts ?? 0;
      if (messageSeq <= lastSeq && messageTs <= lastTs) {
        console.log(`忽略过期消息: seq=${messageSeq}, ts=${messageTs}`);
        return;
      }
      
      // 更新状态
      const newState: TaskProgressState = {
        task_id: progressMessage.task_id ?? taskId,
        project_id: progressMessage.project_id,
        progress: progressMessage.progress,
        step: progressMessage.step ?? 0,
        total: progressMessage.total ?? 0,
        phase: progressMessage.phase ?? 'unknown',
        message: progressMessage.message ?? '',
        status: progressMessage.status,
        seq: messageSeq,
        ts: messageTs,
        meta: progressMessage.meta,
        last_updated: Date.now()
      };

      setTaskState(newState);
      setLastSeq(messageSeq);
      setLastTs(messageTs);
      
      // 触发回调
      onProgressUpdate?.(newState);
      
      // 检查终态
      if (progressMessage.status === 'completed') {
        onTaskComplete?.(newState);
        // 延迟进行终态校准
        setTimeout(() => performFinalStateCheck(projectId), 1000);
      } else if (progressMessage.status === 'failed') {
        onTaskFailed?.(newState);
        // 延迟进行终态校准
        setTimeout(() => performFinalStateCheck(projectId), 1000);
      }
    }
  }, [taskId, lastSeq, lastTs, onProgressUpdate, onTaskComplete, onTaskFailed]);

  // WebSocket连接
  const { 
    isConnected, 
    subscribeToTask, 
    unsubscribeFromTask
  } = useWebSocket({
    userId,
    onMessage: handleWebSocketMessage
  });

  // 终态校准：从HTTP API获取最新状态
  const performFinalStateCheck = useCallback(async (projectId?: string) => {
    if (finalStateChecked.current) return;

    if (!projectId) {
      console.warn(`跳过终态校准，缺少 project_id: ${taskId}`);
      return;
    }

    finalStateChecked.current = true;

    try {
      console.log(`执行终态校准: ${taskId} -> ${projectId}`);
      const response = await projectApi.getProcessingStatus(projectId);

      if (response) {
        const apiState: TaskProgressState = {
          task_id: taskId,
          project_id: projectId,
          progress: response.progress || 0,
          step: response.current_step || 0,
          total: 6,
          phase: 'unknown',
          message: response.step_name || '未知状态',
          status: response.status || 'unknown',
          seq: lastSeq + 1,
          ts: Date.now() / 1000,
          last_updated: Date.now()
        };

        setTaskState(apiState);
        console.log('终态校准完成:', apiState);
      }
    } catch (error) {
      console.error('终态校准失败:', error);
      finalStateChecked.current = false;
    }
  }, [taskId, lastSeq]);

  // 订阅任务进度
  const subscribe = useCallback(() => {
    if (isConnected && !isSubscribed) {
      const success = subscribeToTask(taskId);
      if (success) {
        setIsSubscribed(true);
        console.log(`已订阅任务进度: ${taskId}`);
      }
    }
  }, [isConnected, isSubscribed, subscribeToTask, taskId]);

  // 取消订阅任务进度
  const unsubscribe = useCallback(() => {
    if (isConnected && isSubscribed) {
      const success = unsubscribeFromTask(taskId);
      if (success) {
        setIsSubscribed(false);
        console.log(`已取消订阅任务进度: ${taskId}`);
      }
    }
  }, [isConnected, isSubscribed, unsubscribeFromTask, taskId]);

  // 自动订阅/取消订阅
  useEffect(() => {
    if (isConnected) {
      subscribe();
    } else {
      setIsSubscribed(false);
    }
    
    return () => {
      if (isSubscribed) {
        unsubscribe();
      }
    };
  }, [isConnected, subscribe, unsubscribe, isSubscribed]);

  // 组件卸载时清理
  useEffect(() => {
    return () => {
      if (isSubscribed) {
        unsubscribe();
      }
    };
  }, [isSubscribed, unsubscribe]);

  return {
    taskState,
    isConnected,
    isSubscribed,
    subscribe,
    unsubscribe,
    performFinalStateCheck
  };
};

