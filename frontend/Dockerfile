FROM node:22-alpine

WORKDIR /app
RUN chown node:node /app
USER node

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci --ignore-scripts

# Só o que o `next dev` usa: copiar o contexto inteiro arrastaria para a imagem o que o .dockerignore esquecer.
COPY --chown=node:node app ./app
COPY --chown=node:node components ./components
COPY --chown=node:node hooks ./hooks
COPY --chown=node:node lib ./lib
COPY --chown=node:node types.ts next.config.mjs postcss.config.mjs tailwind.config.ts tsconfig.json ./

EXPOSE 3000

CMD ["npm", "run", "dev"]
