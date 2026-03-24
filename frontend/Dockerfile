FROM node:20-alpine

WORKDIR /app

COPY package*.json ./

# 清理并重新安装依赖
RUN rm -rf node_modules package-lock.json && npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
